"""
VLM (視覺語言模型) 配置管理
支援多種 VLM 提供者的配置和切換
"""

import os
from dataclasses import dataclass
from typing import Optional, Dict, Any
from enum import Enum

class VLMProvider(Enum):
    """支援的 VLM 提供者"""
    OPENAI_GPT4_VISION = "openai_gpt4_vision"
    CLAUDE_VISION = "claude_vision"
    LLAVA_LOCAL = "llava_local"
    OLLAMA_LLAVA = "ollama_llava"
    MOONDREAM_LOCAL = "moondream_local"
    GEMINI_VISION = "gemini_vision"

@dataclass
class VLMConfig:
    """VLM 配置類"""
    provider: VLMProvider
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    model_name: Optional[str] = None
    max_tokens: int = 1000
    temperature: float = 0.1
    timeout: int = 30
    max_retries: int = 3
    
    # 本地模型特定配置
    model_path: Optional[str] = None
    device: str = "cuda"  # cuda, cpu, mps
    local_api_url: Optional[str] = None  # 本地 API 端點 (如 Ollama)
    local_model_name: Optional[str] = None  # 本地模型名稱
    
    # 圖像處理配置
    image_quality: str = "high"  # high, low, auto
    max_image_size: tuple = (1024, 768)
    compression_quality: int = 85

def get_default_config(provider: VLMProvider) -> VLMConfig:
    """獲取默認配置"""
    configs = {
        VLMProvider.OPENAI_GPT4_VISION: VLMConfig(
            provider=provider,
            api_key=os.getenv("OPENAI_API_KEY"),
            model_name="gpt-4-vision-preview",
            max_tokens=1000,
            temperature=0.1
        ),
        VLMProvider.CLAUDE_VISION: VLMConfig(
            provider=provider,
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            model_name="claude-3-sonnet-20240229",
            max_tokens=1000,
            temperature=0.1
        ),
        VLMProvider.GEMINI_VISION: VLMConfig(
            provider=provider,
            api_key=os.getenv("GOOGLE_API_KEY"),
            model_name="gemini-pro-vision",
            max_tokens=1000,
            temperature=0.1
        ),
        VLMProvider.LLAVA_LOCAL: VLMConfig(
            provider=provider,
            model_path=os.getenv("LLAVA_MODEL_PATH", "./models/llava-1.5-7b"),
            device="cuda" if os.getenv("CUDA_AVAILABLE") == "true" else "cpu",
            max_tokens=1000,
            temperature=0.1
        ),
        VLMProvider.OLLAMA_LLAVA: VLMConfig(
            provider=provider,
            local_api_url=os.getenv("OLLAMA_API_URL", "http://localhost:11434"),
            local_model_name=os.getenv("OLLAMA_MODEL", "llava:latest"),
            max_tokens=1000,
            temperature=0.1
        ),
        VLMProvider.MOONDREAM_LOCAL: VLMConfig(
            provider=provider,
            model_path=os.getenv("MOONDREAM_MODEL_PATH", "./models/moondream2"),
            device="cuda" if os.getenv("CUDA_AVAILABLE") == "true" else "cpu",
            max_tokens=1000,
            temperature=0.1
        )
    }
    return configs.get(provider, VLMConfig(provider=provider))

def validate_config(config: VLMConfig) -> tuple[bool, str]:
    """驗證 VLM 配置"""
    if config.provider in [VLMProvider.OPENAI_GPT4_VISION, VLMProvider.CLAUDE_VISION, VLMProvider.GEMINI_VISION]:
        if not config.api_key:
            return False, f"缺少 {config.provider.value} 的 API 金鑰"
    
    elif config.provider == VLMProvider.LLAVA_LOCAL:
        if not config.model_path:
            return False, "LLaVA 本地模型需要指定 model_path"
        if not os.path.exists(config.model_path):
            return False, f"LLaVA 模型路徑不存在: {config.model_path}"
    
    elif config.provider == VLMProvider.OLLAMA_LLAVA:
        if not config.local_api_url:
            return False, "Ollama 需要指定 local_api_url"
        if not config.local_model_name:
            return False, "Ollama 需要指定 local_model_name"
    
    elif config.provider == VLMProvider.MOONDREAM_LOCAL:
        if not config.model_path:
            return False, "Moondream 本地模型需要指定 model_path"
        if not os.path.exists(config.model_path):
            return False, f"Moondream 模型路徑不存在: {config.model_path}"
    
    return True, "配置有效"

# 撲克遊戲狀態提示模板
POKER_ANALYSIS_PROMPT = """
請分析這張撲克桌的截圖，並以 JSON 格式返回遊戲狀態。請識別：

1. 玩家信息：
   - 玩家位置和名稱
   - 籌碼數量
   - 手牌（如果可見）
   - 當前動作狀態

2. 公共牌：
   - 翻牌圈 (flop) 的牌
   - 轉牌 (turn) 的牌  
   - 河牌 (river) 的牌

3. 底池信息：
   - 當前底池大小
   - 當前下注金額
   - 盲注級別

4. 遊戲階段：
   - 當前是翻牌前/翻牌後/轉牌/河牌階段
   - 輪到誰行動

請使用以下 JSON 格式回應：
{
  "game_stage": "preflop|flop|turn|river",
  "pot": 數字,
  "current_bet": 數字,
  "blinds": {"small": 數字, "big": 數字},
  "community_cards": ["牌面", "牌面", ...],
  "players": [
    {
      "position": "位置名稱",
      "name": "玩家名稱", 
      "stack": 籌碼數量,
      "hand": ["牌面", "牌面"] (如果可見),
      "action": "fold|call|raise|check|all-in",
      "bet_amount": 數字,
      "is_active": true/false
    }
  ],
  "action_on": "輪到誰行動的玩家名稱",
  "confidence": 0.0-1.0的信心度分數
}

如果某些信息無法識別，請使用 null 或空值。
"""
