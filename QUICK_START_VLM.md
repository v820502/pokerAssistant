# 本地 VLM 快速測試指南

## 🚀 快速開始

### 1. 執行自動設置腳本

```bash
# 運行一鍵設置腳本
./setup_local_vlm.sh

# 選擇選項 1 (Ollama + LLaVA，推薦)
```

### 2. 驗證安裝

```bash
# 檢查 Ollama 狀態
ollama list

# 檢查 VLM 連接
python -m src.main --vlm-status --vlm ollama
```

### 3. 執行測試

```bash
# VLM 功能測試
python -m src.main --test-vlm --vlm ollama

# 如果 Ollama 不可用，嘗試 Moondream
python -m src.main --test-vlm --vlm moondream
```

## 🔧 手動設置 (進階用戶)

### Ollama + LLaVA 手動設置

```bash
# 1. 安裝 Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 2. 啟動服務
ollama serve &

# 3. 下載模型
ollama pull llava:latest

# 4. 設置環境變數
export OLLAMA_API_URL="http://localhost:11434"
export OLLAMA_MODEL="llava:latest"
```

### Moondream 手動設置

```bash
# 1. 安裝依賴
pip install transformers torch accelerate

# 2. 下載模型
mkdir -p models
cd models
git clone https://huggingface.co/vikhyatk/moondream2
cd ..

# 3. 設置環境變數
export MOONDREAM_MODEL_PATH="$(pwd)/models/moondream2"
export CUDA_AVAILABLE="true"  # 如果有 GPU
```

## 🧪 測試指令

### 基本測試

```bash
# 檢查系統狀態
python -m src.main --vlm-status

# 測試特定 VLM
python -m src.main --vlm-status --vlm ollama
python -m src.main --vlm-status --vlm moondream

# VLM 功能測試
python -m src.main --test-vlm --vlm ollama
```

### 實際應用測試

```bash
# 如果有撲克遊戲窗口
python -m src.main --window "PokerStars" --vlm ollama

# 測試模式 (使用測試圖像)
python -m src.main --test-mode --vlm moondream
```

## 🛠️ 故障排除

### Ollama 問題

#### 服務無法啟動
```bash
# 檢查埠口
lsof -i :11434

# 殺死現有進程
pkill ollama

# 重新啟動
ollama serve
```

#### 模型下載失敗
```bash
# 檢查網路
curl -I https://ollama.ai

# 重試下載
ollama pull llava:latest --verbose
```

### Moondream 問題

#### 記憶體不足
```bash
# 使用 CPU
export CUDA_AVAILABLE="false"

# 檢查記憶體使用
free -h
```

#### 模型載入失敗
```bash
# 檢查模型文件
ls -la models/moondream2/

# 重新下載
rm -rf models/moondream2
git clone https://huggingface.co/vikhyatk/moondream2 models/moondream2
```

## 📊 效能指標

### 預期效能 (參考值)

| VLM | 推理時間 | 記憶體使用 | GPU 需求 |
|-----|----------|------------|----------|
| Ollama LLaVA 7B | 2-4 秒 | 6-8GB | 可選 |
| Ollama LLaVA 13B | 4-8 秒 | 10-16GB | 推薦 |
| Moondream | 1-3 秒 | 2-4GB | 可選 |

### 效能測試

```bash
# 測試推理速度
time python -m src.main --test-vlm --vlm ollama

# 監控記憶體使用
htop
# 或
watch free -h
```

## ✅ 驗證檢查清單

- [ ] Ollama 服務正在運行 (`pgrep ollama`)
- [ ] LLaVA 模型已下載 (`ollama list`)
- [ ] 環境變數已設置 (`env | grep OLLAMA`)
- [ ] VLM 狀態檢查通過 (`python -m src.main --vlm-status --vlm ollama`)
- [ ] 測試圖像分析成功 (`python -m src.main --test-vlm --vlm ollama`)

## 🎯 下一步

1. **完成設置** - 確保至少一個本地 VLM 可用
2. **執行測試** - 運行完整的測試套件
3. **開始使用** - 在實際撲克遊戲中測試
4. **效能調整** - 根據硬體配置優化設置

如需更詳細的說明，請參考 `LOCAL_VLM_SETUP.md`
