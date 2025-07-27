# VLM (視覺語言模型) 配置說明

## 環境變數設置

在使用 VLM 功能之前，請設置相應的 API 金鑰：

### OpenAI GPT-4 Vision
```bash
export OPENAI_API_KEY="your-openai-api-key"
```

### Claude Vision  
```bash
export ANTHROPIC_API_KEY="your-anthropic-api-key"
```

### Google Gemini Vision
```bash
export GOOGLE_API_KEY="your-google-api-key"
```

### 本地模型 (LLaVA)
```bash
export LLAVA_MODEL_PATH="/path/to/llava/model"
export CUDA_AVAILABLE="true"  # 如果有 CUDA 支援
```

## 使用方法

### 1. 測試 VLM 連接
```bash
python -m src.main --test-vlm --vlm openai
```

### 2. 查看 VLM 狀態
```bash
python -m src.main --vlm-status
```

### 3. 使用不同的 VLM 提供者
```bash
# 使用 OpenAI GPT-4 Vision (默認)
python -m src.main --window "PokerStars" --vlm openai

# 使用 Claude Vision
python -m src.main --window "PokerStars" --vlm claude

# 使用 Gemini Vision
python -m src.main --window "PokerStars" --vlm gemini

# 使用本地 LLaVA 模型
python -m src.main --window "PokerStars" --vlm llava
```

## 功能特點

### 1. 多 VLM 支援
- OpenAI GPT-4 Vision - 高準確度，需要網路連接
- Claude Vision - 替代選擇，良好的結構化輸出
- Google Gemini Vision - Google 的視覺模型
- LLaVA 本地模型 - 離線運行（未來實現）

### 2. 智能備用機制
- 如果 VLM 不可用，自動切換到備用模式
- 提供模擬的遊戲狀態，確保系統繼續運行

### 3. 詳細的遊戲狀態識別
- 遊戲階段識別 (翻牌前/翻牌後/轉牌/河牌)
- 玩家信息 (位置、籌碼、手牌、動作)
- 公共牌識別
- 底池和下注金額
- 盲注級別

### 4. 錯誤處理和日誌
- 統一的錯誤處理機制
- 詳細的日誌記錄
- 連接狀態監控

## 配置選項

VLM 配置可以通過 `vlm_config.py` 進行調整：

- `max_tokens`: 最大輸出 token 數量
- `temperature`: 模型創造性參數 (0.0-1.0)
- `image_quality`: 圖像質量設置
- `max_image_size`: 最大圖像尺寸
- `compression_quality`: JPEG 壓縮質量

## 故障排除

### 1. API 金鑰問題
確保環境變數正確設置，API 金鑰有效且有足夠的配額。

### 2. 網路連接問題
檢查網路連接，某些地區可能需要代理才能訪問 API。

### 3. 圖像識別準確度
- 確保撲克桌界面清晰可見
- 避免被其他視窗遮擋
- 使用較高的圖像質量設置

### 4. 效能問題
- 調整圖像尺寸和壓縮質量
- 選擇較快的 VLM 提供者
- 考慮使用本地模型以減少網路延遲
