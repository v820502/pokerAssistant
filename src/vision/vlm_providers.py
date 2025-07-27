"""
VLM 提供者抽象基類和具體實現
支援多種視覺語言模型的統一接口
"""

import base64
import json
import logging
import aiohttp
import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from dataclasses import asdict

from .vlm_config import VLMConfig, VLMProvider, POKER_ANALYSIS_PROMPT
from ..utils.error_handling import VisionProcessingError, handle_errors, safe_execute

logger = logging.getLogger(__name__)

class VLMProvider_Base(ABC):
    """VLM 提供者基類"""
    
    def __init__(self, config: VLMConfig):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    async def analyze_poker_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """分析撲克圖像並返回遊戲狀態"""
        pass
    
    @abstractmethod
    def validate_connection(self) -> bool:
        """驗證與 VLM 服務的連接"""
        pass
    
    def encode_image_base64(self, image_bytes: bytes) -> str:
        """將圖像編碼為 base64"""
        return base64.b64encode(image_bytes).decode('utf-8')
    
    def parse_poker_response(self, response_text: str) -> Dict[str, Any]:
        """解析 VLM 返回的撲克分析結果"""
        try:
            # 嘗試提取 JSON 部分
            response_text = response_text.strip()
            
            # 如果響應包含 ```json 標記，提取其中的內容
            if "```json" in response_text:
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                if end != -1:
                    response_text = response_text[start:end].strip()
            
            # 嘗試解析 JSON
            result = json.loads(response_text)
            
            # 驗證必要字段
            required_fields = ["game_stage", "pot", "community_cards", "players"]
            for field in required_fields:
                if field not in result:
                    self.logger.warning(f"缺少必要字段: {field}")
                    result[field] = self._get_default_value(field)
            
            return result
            
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON 解析失敗: {e}")
            self.logger.debug(f"原始響應: {response_text}")
            return self._get_fallback_game_state()
        except Exception as e:
            self.logger.error(f"解析響應時發生錯誤: {e}")
            return self._get_fallback_game_state()
    
    def _get_default_value(self, field: str) -> Any:
        """獲取字段的默認值"""
        defaults = {
            "game_stage": "unknown",
            "pot": 0,
            "current_bet": 0,
            "blinds": {"small": 0, "big": 0},
            "community_cards": [],
            "players": [],
            "action_on": None,
            "confidence": 0.0
        }
        return defaults.get(field, None)
    
    def _get_fallback_game_state(self) -> Dict[str, Any]:
        """獲取備用的遊戲狀態"""
        return {
            "game_stage": "unknown",
            "pot": 0,
            "current_bet": 0,
            "blinds": {"small": 0, "big": 0},
            "community_cards": [],
            "players": [],
            "action_on": None,
            "confidence": 0.0,
            "error": "VLM 分析失敗，使用備用狀態"
        }


class OpenAIGPT4VisionProvider(VLMProvider_Base):
    """OpenAI GPT-4 Vision 提供者"""
    
    def __init__(self, config: VLMConfig):
        super().__init__(config)
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """初始化 OpenAI 客戶端"""
        try:
            import openai
            self.client = openai.AsyncOpenAI(api_key=self.config.api_key)
            self.logger.info("OpenAI GPT-4 Vision 客戶端初始化成功")
        except ImportError:
            raise VisionProcessingError("請安裝 openai 包: pip install openai")
        except Exception as e:
            raise VisionProcessingError(f"OpenAI 客戶端初始化失敗: {e}")
    
    @handle_errors(fallback_return=None)
    async def analyze_poker_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """使用 GPT-4 Vision 分析撲克圖像"""
        if not self.client:
            raise VisionProcessingError("OpenAI 客戶端未初始化")
        
        try:
            # 編碼圖像
            image_base64 = self.encode_image_base64(image_bytes)
            
            # 構建請求
            response = await self.client.chat.completions.create(
                model=self.config.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": POKER_ANALYSIS_PROMPT
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}",
                                    "detail": self.config.image_quality
                                }
                            }
                        ]
                    }
                ],
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            # 解析響應
            response_text = response.choices[0].message.content
            self.logger.info("GPT-4 Vision 分析完成")
            self.logger.debug(f"原始響應: {response_text}")
            
            return self.parse_poker_response(response_text)
            
        except Exception as e:
            self.logger.error(f"GPT-4 Vision 分析失敗: {e}")
            raise VisionProcessingError(f"GPT-4 Vision 分析失敗: {e}")
    
    def validate_connection(self) -> bool:
        """驗證 OpenAI 連接"""
        try:
            # 這裡可以實現一個簡單的連接測試
            return bool(self.client and self.config.api_key)
        except Exception:
            return False


class ClaudeVisionProvider(VLMProvider_Base):
    """Claude Vision 提供者"""
    
    def __init__(self, config: VLMConfig):
        super().__init__(config)
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """初始化 Claude 客戶端"""
        try:
            import anthropic
            self.client = anthropic.AsyncAnthropic(api_key=self.config.api_key)
            self.logger.info("Claude Vision 客戶端初始化成功")
        except ImportError:
            raise VisionProcessingError("請安裝 anthropic 包: pip install anthropic")
        except Exception as e:
            raise VisionProcessingError(f"Claude 客戶端初始化失敗: {e}")
    
    @handle_errors(fallback_return=None)
    async def analyze_poker_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """使用 Claude Vision 分析撲克圖像"""
        if not self.client:
            raise VisionProcessingError("Claude 客戶端未初始化")
        
        try:
            # 編碼圖像
            image_base64 = self.encode_image_base64(image_bytes)
            
            # 構建請求
            response = await self.client.messages.create(
                model=self.config.model_name,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": POKER_ANALYSIS_PROMPT
                            },
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/jpeg",
                                    "data": image_base64
                                }
                            }
                        ]
                    }
                ]
            )
            
            # 解析響應
            response_text = response.content[0].text
            self.logger.info("Claude Vision 分析完成")
            self.logger.debug(f"原始響應: {response_text}")
            
            return self.parse_poker_response(response_text)
            
        except Exception as e:
            self.logger.error(f"Claude Vision 分析失敗: {e}")
            raise VisionProcessingError(f"Claude Vision 分析失敗: {e}")
    
    def validate_connection(self) -> bool:
        """驗證 Claude 連接"""
        try:
            return bool(self.client and self.config.api_key)
        except Exception:
            return False


# VLM 提供者工廠
def create_vlm_provider(config: VLMConfig) -> VLMProvider_Base:
    """創建 VLM 提供者實例"""
    providers = {
        VLMProvider.OPENAI_GPT4_VISION: OpenAIGPT4VisionProvider,
        VLMProvider.CLAUDE_VISION: ClaudeVisionProvider,
        VLMProvider.OLLAMA_LLAVA: OllamaLLaVAProvider,
        VLMProvider.MOONDREAM_LOCAL: MoondreamLocalProvider,
        VLMProvider.LLAVA_LOCAL: LLaVALocalProvider,
        # VLMProvider.GEMINI_VISION: GeminiVisionProvider,  # 待實現
    }
    
    provider_class = providers.get(config.provider)
    if not provider_class:
        raise VisionProcessingError(f"不支援的 VLM 提供者: {config.provider}")
    
    return provider_class(config)


class OllamaLLaVAProvider(VLMProvider_Base):
    """Ollama LLaVA 提供者 - 本地部署的簡單選擇"""
    
    def __init__(self, config: VLMConfig):
        super().__init__(config)
        self.session = None
        self._initialize_session()
    
    def _initialize_session(self):
        """初始化 HTTP 會話"""
        try:
            self.session = aiohttp.ClientSession()
            self.logger.info(f"Ollama 會話初始化成功，API URL: {self.config.local_api_url}")
        except Exception as e:
            raise VisionProcessingError(f"Ollama 會話初始化失敗: {e}")
    
    @handle_errors(fallback_return=None)
    async def analyze_poker_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """使用 Ollama LLaVA 分析撲克圖像"""
        if not self.session:
            raise VisionProcessingError("Ollama 會話未初始化")
        
        try:
            # 編碼圖像
            image_base64 = self.encode_image_base64(image_bytes)
            
            # 構建 Ollama API 請求
            payload = {
                "model": self.config.local_model_name,
                "prompt": POKER_ANALYSIS_PROMPT,
                "images": [image_base64],
                "stream": False,
                "options": {
                    "temperature": self.config.temperature,
                    "num_predict": self.config.max_tokens
                }
            }
            
            # 發送請求
            async with self.session.post(
                f"{self.config.local_api_url}/api/generate",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.config.timeout)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    response_text = result.get("response", "")
                    
                    self.logger.info("Ollama LLaVA 分析完成")
                    self.logger.debug(f"原始響應: {response_text}")
                    
                    return self.parse_poker_response(response_text)
                else:
                    error_text = await response.text()
                    raise VisionProcessingError(f"Ollama API 錯誤 {response.status}: {error_text}")
            
        except asyncio.TimeoutError:
            self.logger.error("Ollama API 請求超時")
            raise VisionProcessingError("Ollama API 請求超時")
        except Exception as e:
            self.logger.error(f"Ollama LLaVA 分析失敗: {e}")
            raise VisionProcessingError(f"Ollama LLaVA 分析失敗: {e}")
    
    def validate_connection(self) -> bool:
        """驗證 Ollama 連接"""
        try:
            return bool(self.session and self.config.local_api_url)
        except Exception:
            return False
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()


class MoondreamLocalProvider(VLMProvider_Base):
    """Moondream 本地提供者 - 輕量級本地 VLM"""
    
    def __init__(self, config: VLMConfig):
        super().__init__(config)
        self.model = None
        self.tokenizer = None
        self._initialize_model()
    
    def _initialize_model(self):
        """初始化 Moondream 模型"""
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            
            self.logger.info(f"載入 Moondream 模型: {self.config.model_path}")
            
            # 載入模型和 tokenizer
            self.model = AutoModelForCausalLM.from_pretrained(
                self.config.model_path,
                trust_remote_code=True,
                device_map=self.config.device
            )
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.config.model_path,
                trust_remote_code=True
            )
            
            self.logger.info("Moondream 模型載入成功")
            
        except ImportError:
            raise VisionProcessingError("請安裝 transformers: pip install transformers torch")
        except Exception as e:
            raise VisionProcessingError(f"Moondream 模型初始化失敗: {e}")
    
    @handle_errors(fallback_return=None)
    async def analyze_poker_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """使用 Moondream 分析撲克圖像"""
        if not self.model or not self.tokenizer:
            raise VisionProcessingError("Moondream 模型未初始化")
        
        try:
            from PIL import Image
            import io
            import torch
            
            # 將 bytes 轉換為 PIL Image
            image = Image.open(io.BytesIO(image_bytes))
            
            # 簡化的撲克分析提示
            simple_prompt = """Analyze this poker table image and describe:
1. Game stage (preflop/flop/turn/river)
2. Pot size
3. Community cards visible
4. Number of players
5. Any bet amounts visible

Respond in JSON format."""
            
            # 在新線程中運行模型推理
            def run_inference():
                with torch.no_grad():
                    response = self.model.answer_question(
                        image, 
                        simple_prompt,
                        tokenizer=self.tokenizer,
                        max_new_tokens=self.config.max_tokens
                    )
                    return response
            
            loop = asyncio.get_event_loop()
            response_text = await loop.run_in_executor(None, run_inference)
            
            self.logger.info("Moondream 分析完成")
            self.logger.debug(f"原始響應: {response_text}")
            
            return self.parse_poker_response(response_text)
            
        except Exception as e:
            self.logger.error(f"Moondream 分析失敗: {e}")
            raise VisionProcessingError(f"Moondream 分析失敗: {e}")
    
    def validate_connection(self) -> bool:
        """驗證 Moondream 模型載入"""
        try:
            return bool(self.model and self.tokenizer)
        except Exception:
            return False


class LLaVALocalProvider(VLMProvider_Base):
    """LLaVA 本地提供者 - 完整的本地部署"""
    
    def __init__(self, config: VLMConfig):
        super().__init__(config)
        self.model = None
        self.tokenizer = None
        self.image_processor = None
        self._initialize_model()
    
    def _initialize_model(self):
        """初始化 LLaVA 模型"""
        try:
            self.logger.warning("LLaVA 本地模型實現需要額外的設置和依賴")
            self.logger.info("建議使用 Ollama + LLaVA 作為替代方案")
            
        except Exception as e:
            raise VisionProcessingError(f"LLaVA 模型初始化失敗: {e}")
    
    @handle_errors(fallback_return=None)
    async def analyze_poker_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """使用 LLaVA 分析撲克圖像"""
        self.logger.warning("LLaVA 本地模型尚未完整實現，建議使用 'ollama' 提供者")
        raise VisionProcessingError("LLaVA 本地模型需要額外設置，請使用 'ollama' 提供者")
    
    def validate_connection(self) -> bool:
        """驗證 LLaVA 模型"""
        return False
