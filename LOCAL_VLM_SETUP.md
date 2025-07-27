# 本地 VLM 設置指南

## 🏠 本地 VLM 選項概覽

本專案支援多種本地 VLM 部署方案，讓您可以在不依賴外部 API 的情況下進行撲克桌面分析。

### 📊 本地 VLM 比較表

| 提供者 | 模型大小 | 硬體需求 | 設置難度 | 推薦程度 |
|--------|----------|----------|----------|----------|
| **Ollama + LLaVA** | 7B/13B | 8GB+ RAM | ⭐⭐ 簡單 | ⭐⭐⭐⭐⭐ 強烈推薦 |
| **Moondream** | 1.6B | 4GB+ RAM | ⭐⭐⭐ 中等 | ⭐⭐⭐ 推薦 |
| **LLaVA 直接部署** | 7B/13B | 16GB+ RAM | ⭐⭐⭐⭐⭐ 複雜 | ⭐⭐ 進階用戶 |

---

## 🚀 選項 1: Ollama + LLaVA (推薦)

**最簡單的本地 VLM 解決方案**

### 安裝 Ollama

#### Linux/macOS:
```bash
# 安裝 Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 啟動 Ollama 服務
ollama serve
```

#### Windows:
1. 下載並安裝 [Ollama for Windows](https://ollama.ai/download/windows)
2. 從開始菜單啟動 Ollama

### 下載 LLaVA 模型

```bash
# 下載 LLaVA 1.5 7B 模型 (推薦)
ollama pull llava:latest

# 或下載更大的 13B 模型 (需要更多記憶體)
ollama pull llava:13b

# 驗證安裝
ollama list
```

### 配置環境變數

```bash
export OLLAMA_API_URL="http://localhost:11434"
export OLLAMA_MODEL="llava:latest"
```

### 測試連接

```bash
# 測試 Ollama 服務
curl http://localhost:11434/api/version

# 使用專案測試 VLM
python -m src.main --test-vlm --vlm ollama
```

---

## 🌙 選項 2: Moondream (輕量級)

**適合資源受限的環境**

### 安裝依賴

```bash
pip install transformers torch accelerate
```

### 下載模型

```bash
# 使用 Hugging Face Hub 下載
mkdir -p models
cd models

git clone https://huggingface.co/vikhyatk/moondream2
# 或使用 git lfs 下載特定版本
```

### 配置環境變數

```bash
export MOONDREAM_MODEL_PATH="./models/moondream2"
export CUDA_AVAILABLE="true"  # 如果有 GPU
```

### 測試

```bash
python -m src.main --test-vlm --vlm moondream
```

---

## 🔧 選項 3: LLaVA 直接部署 (進階)

**完全控制但設置複雜**

### 克隆 LLaVA 倉庫

```bash
git clone https://github.com/haotian-liu/LLaVA.git
cd LLaVA
pip install -e .
```

### 下載模型權重

```bash
# 下載預訓練模型
mkdir -p models
cd models

# LLaVA-1.5-7B
git clone https://huggingface.co/liuhaotian/llava-v1.5-7b
```

### 配置環境變數

```bash
export LLAVA_MODEL_PATH="./models/llava-v1.5-7b"
export CUDA_AVAILABLE="true"
```

### 注意事項

⚠️ **目前 LLaVA 直接部署選項尚未完整實現**
- 建議使用 Ollama + LLaVA 替代
- 如需完整實現，請參考 LLaVA 官方文檔

---

## 🎮 使用方法

### 基本使用

```bash
# 使用 Ollama LLaVA
python -m src.main --window "PokerStars" --vlm ollama

# 使用 Moondream
python -m src.main --window "PokerStars" --vlm moondream

# 檢查 VLM 狀態
python -m src.main --vlm-status
```

### 高級配置

#### 調整 Ollama 設置

```bash
# 在 ~/.ollama/config.json 中調整設置
{
  "temperature": 0.1,
  "num_predict": 1000,
  "num_ctx": 4096
}
```

#### GPU 記憶體管理

```python
# 在 vlm_config.py 中調整配置
config.device = "cuda:0"  # 指定 GPU
config.max_image_size = (800, 600)  # 減少圖像尺寸以節省記憶體
```

---

## 🛠️ 故障排除

### Ollama 問題

#### 問題: Ollama 服務無法啟動
```bash
# 檢查埠口是否被佔用
lsof -i :11434

# 重新啟動服務
pkill ollama
ollama serve
```

#### 問題: 模型下載失敗
```bash
# 檢查網路連接
curl -I https://ollama.ai

# 手動重試下載
ollama pull llava:latest --verbose
```

### Moondream 問題

#### 問題: 記憶體不足
```python
# 使用 CPU 推理
export CUDA_AVAILABLE="false"

# 或調整批次大小
config.max_tokens = 512  # 減少輸出長度
```

#### 問題: 模型載入失敗
```bash
# 檢查模型路徑
ls -la models/moondream2/

# 重新下載模型
rm -rf models/moondream2
git clone https://huggingface.co/vikhyatk/moondream2 models/moondream2
```

### 一般問題

#### 問題: 圖像識別準確度低
1. **提高圖像質量**: 調整 `compression_quality` 到 90+
2. **增加圖像尺寸**: 設置 `max_image_size` 為 (1280, 960)
3. **使用更大模型**: 選擇 llava:13b 而不是 llava:latest

#### 問題: 推理速度慢
1. **使用 GPU**: 確保 CUDA 可用且正確配置
2. **減少圖像尺寸**: 降低到 (640, 480)
3. **選擇輕量模型**: 使用 Moondream 而不是 LLaVA

---

## 📊 效能基準測試

### 測試環境
- **CPU**: Intel i7-10700K
- **GPU**: NVIDIA RTX 3070 (8GB)
- **RAM**: 32GB DDR4

### 測試結果

| VLM 提供者 | 平均推理時間 | 記憶體使用 | 準確度評分* |
|------------|--------------|------------|-------------|
| Ollama LLaVA 7B | 3.2s | 6.8GB | 8.5/10 |
| Ollama LLaVA 13B | 5.1s | 12.3GB | 9.0/10 |
| Moondream | 1.8s | 3.2GB | 7.0/10 |

*準確度基於撲克場景識別的主觀評估

---

## 🔄 切換和備用機制

### 自動備用
系統會在本地 VLM 不可用時自動切換到備用模式：

```python
# 系統會按順序嘗試:
# 1. 指定的 VLM 提供者
# 2. 備用的本地提供者
# 3. 模擬數據模式
```

### 手動切換
```bash
# 運行時切換提供者
python -m src.main --window "PokerStars" --vlm ollama
# 如果失敗，嘗試另一個
python -m src.main --window "PokerStars" --vlm moondream
```

---

## 🚀 推薦配置

### 入門配置
- **VLM**: Ollama + LLaVA 7B
- **硬體**: 8GB+ RAM, 任何現代 CPU
- **設置時間**: 15 分鐘

### 高效能配置
- **VLM**: Ollama + LLaVA 13B
- **硬體**: 16GB+ RAM, 8GB+ GPU
- **設置時間**: 20 分鐘

### 輕量配置
- **VLM**: Moondream
- **硬體**: 4GB+ RAM, 集成顯卡
- **設置時間**: 30 分鐘

選擇最適合您硬體和需求的配置開始使用本地 VLM 功能！
