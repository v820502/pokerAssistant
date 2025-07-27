import unittest
from unittest.mock import patch, MagicMock, AsyncMock
import sys
import os
import asyncio

# Add src to path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.vision.vlm_config import VLMProvider, VLMConfig, get_default_config, validate_config
from src.vision.vlm_providers import OpenAIGPT4VisionProvider, ClaudeVisionProvider, create_vlm_provider
from src.vision.vision import initialize_vlm, get_vlm_status, extract_state

class TestVLMConfig(unittest.TestCase):

    def test_get_default_config(self):
        """測試獲取默認配置"""
        config = get_default_config(VLMProvider.OPENAI_GPT4_VISION)
        self.assertEqual(config.provider, VLMProvider.OPENAI_GPT4_VISION)
        self.assertEqual(config.model_name, "gpt-4-vision-preview")
        self.assertEqual(config.temperature, 0.1)

    def test_validate_config_valid(self):
        """測試有效配置驗證"""
        config = VLMConfig(
            provider=VLMProvider.OPENAI_GPT4_VISION,
            api_key="test-key"
        )
        is_valid, message = validate_config(config)
        self.assertTrue(is_valid)
        self.assertEqual(message, "配置有效")

    def test_validate_config_missing_api_key(self):
        """測試缺少 API 金鑰的配置"""
        config = VLMConfig(provider=VLMProvider.OPENAI_GPT4_VISION)
        is_valid, message = validate_config(config)
        self.assertFalse(is_valid)
        self.assertIn("API 金鑰", message)


class TestVLMProviders(unittest.TestCase):

    def test_create_vlm_provider_openai(self):
        """測試創建 OpenAI 提供者"""
        config = VLMConfig(
            provider=VLMProvider.OPENAI_GPT4_VISION,
            api_key="test-key"
        )
        
        with patch('src.vision.vlm_providers.openai'):
            provider = create_vlm_provider(config)
            self.assertIsInstance(provider, OpenAIGPT4VisionProvider)

    def test_create_vlm_provider_claude(self):
        """測試創建 Claude 提供者"""
        config = VLMConfig(
            provider=VLMProvider.CLAUDE_VISION,
            api_key="test-key"
        )
        
        with patch('src.vision.vlm_providers.anthropic'):
            provider = create_vlm_provider(config)
            self.assertIsInstance(provider, ClaudeVisionProvider)

    @patch('src.vision.vlm_providers.openai')
    def test_openai_provider_initialization(self, mock_openai):
        """測試 OpenAI 提供者初始化"""
        config = VLMConfig(
            provider=VLMProvider.OPENAI_GPT4_VISION,
            api_key="test-key"
        )
        
        mock_client = MagicMock()
        mock_openai.AsyncOpenAI.return_value = mock_client
        
        provider = OpenAIGPT4VisionProvider(config)
        self.assertEqual(provider.client, mock_client)
        mock_openai.AsyncOpenAI.assert_called_once_with(api_key="test-key")

    def test_parse_poker_response_valid_json(self):
        """測試解析有效的撲克響應"""
        config = VLMConfig(provider=VLMProvider.OPENAI_GPT4_VISION)
        
        with patch('src.vision.vlm_providers.openai'):
            provider = OpenAIGPT4VisionProvider(config)
            
            response_text = '''
            {
                "game_stage": "flop",
                "pot": 100,
                "community_cards": ["AS", "KD", "QH"],
                "players": []
            }
            '''
            
            result = provider.parse_poker_response(response_text)
            self.assertEqual(result["game_stage"], "flop")
            self.assertEqual(result["pot"], 100)
            self.assertEqual(len(result["community_cards"]), 3)

    def test_parse_poker_response_with_markdown(self):
        """測試解析包含 markdown 標記的響應"""
        config = VLMConfig(provider=VLMProvider.OPENAI_GPT4_VISION)
        
        with patch('src.vision.vlm_providers.openai'):
            provider = OpenAIGPT4VisionProvider(config)
            
            response_text = '''
            這是撲克桌的分析結果：
            
            ```json
            {
                "game_stage": "turn",
                "pot": 200,
                "community_cards": ["AS", "KD", "QH", "JC"],
                "players": []
            }
            ```
            '''
            
            result = provider.parse_poker_response(response_text)
            self.assertEqual(result["game_stage"], "turn")
            self.assertEqual(result["pot"], 200)


class TestVLMIntegration(unittest.TestCase):

    @patch.dict(os.environ, {'OPENAI_API_KEY': 'test-key'})
    @patch('src.vision.vlm_providers.openai')
    def test_initialize_vlm_success(self, mock_openai):
        """測試 VLM 初始化成功"""
        mock_client = MagicMock()
        mock_openai.AsyncOpenAI.return_value = mock_client
        
        result = initialize_vlm(VLMProvider.OPENAI_GPT4_VISION)
        self.assertTrue(result)

    def test_initialize_vlm_no_api_key(self):
        """測試沒有 API 金鑰時的初始化"""
        with patch.dict(os.environ, {}, clear=True):
            result = initialize_vlm(VLMProvider.OPENAI_GPT4_VISION)
            self.assertFalse(result)

    def test_get_vlm_status_not_initialized(self):
        """測試未初始化時的 VLM 狀態"""
        # 清除全局狀態
        import src.vision.vision as vision_module
        vision_module._vlm_provider = None
        vision_module._current_config = None
        
        status = get_vlm_status()
        self.assertFalse(status["initialized"])
        self.assertIsNone(status["provider"])

    @patch('src.vision.vision._vlm_provider')
    def test_extract_state_fallback(self, mock_provider):
        """測試 VLM 不可用時的備用狀態"""
        mock_provider = None
        
        result = extract_state(b"fake_image_bytes")
        
        # 應該返回備用狀態
        self.assertIn("fallback", result)
        self.assertTrue(result["fallback"])
        self.assertEqual(result["confidence"], 0.0)


class TestAsyncVLMProviders(unittest.IsolatedAsyncioTestCase):
    """異步 VLM 提供者測試"""

    @patch('src.vision.vlm_providers.openai')
    async def test_openai_analyze_poker_image(self, mock_openai):
        """測試 OpenAI 圖像分析"""
        config = VLMConfig(
            provider=VLMProvider.OPENAI_GPT4_VISION,
            api_key="test-key"
        )
        
        # 模擬 API 響應
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = '''
        {
            "game_stage": "flop",
            "pot": 150,
            "community_cards": ["AS", "KD", "QH"],
            "players": []
        }
        '''
        
        mock_client = AsyncMock()
        mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
        mock_openai.AsyncOpenAI.return_value = mock_client
        
        provider = OpenAIGPT4VisionProvider(config)
        result = await provider.analyze_poker_image(b"fake_image_bytes")
        
        self.assertEqual(result["game_stage"], "flop")
        self.assertEqual(result["pot"], 150)
        self.assertEqual(len(result["community_cards"]), 3)


if __name__ == '__main__':
    unittest.main()
