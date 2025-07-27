#!/bin/bash
# Local VLM 快速設置腳本

set -e

echo "🚀 本地 VLM 設置助手"
echo "=================="

# 檢測作業系統
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
else
    echo "❌ 不支援的作業系統: $OSTYPE"
    echo "目前支援: Linux, macOS"
    exit 1
fi

echo "✅ 檢測到作業系統: $OS"

# 檢查 Python 環境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python 3"
    echo "請先安裝 Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "✅ Python 版本: $PYTHON_VERSION"

# 選擇 VLM 提供者
echo ""
echo "🤖 選擇 VLM 提供者:"
echo "1) Ollama + LLaVA (推薦) - 簡單設置，良好效能"
echo "2) Moondream - 輕量級，低資源需求"
echo "3) 僅安裝依賴 - 稍後手動配置"

read -p "請選擇 (1-3): " choice

case $choice in
    1)
        VLM_PROVIDER="ollama"
        ;;
    2)
        VLM_PROVIDER="moondream"
        ;;
    3)
        VLM_PROVIDER="deps_only"
        ;;
    *)
        echo "❌ 無效選擇"
        exit 1
        ;;
esac

echo "✅ 選擇的提供者: $VLM_PROVIDER"

# 檢查並創建虛擬環境
if [ ! -d "venv" ]; then
    echo ""
    echo "🔧 創建 Python 虛擬環境..."
    python3 -m venv venv
fi

# 激活虛擬環境
echo "🔧 激活虛擬環境..."
source venv/bin/activate

# 升級 pip
echo "🔧 升級 pip..."
pip install --upgrade pip

# 安裝基本依賴
echo "🔧 安裝專案依賴..."
pip install -r requirements.txt

# 根據選擇安裝特定 VLM 依賴
if [ "$VLM_PROVIDER" = "ollama" ]; then
    echo ""
    echo "🦙 設置 Ollama + LLaVA..."
    
    # 檢查是否已安裝 Ollama
    if ! command -v ollama &> /dev/null; then
        echo "📥 安裝 Ollama..."
        if [ "$OS" = "linux" ]; then
            curl -fsSL https://ollama.ai/install.sh | sh
        elif [ "$OS" = "macos" ]; then
            echo "請訪問 https://ollama.ai 下載 macOS 版本"
            echo "安裝後請重新運行此腳本"
            exit 1
        fi
    else
        echo "✅ Ollama 已安裝"
    fi
    
    # 啟動 Ollama 服務 (在背景運行)
    echo "🚀 啟動 Ollama 服務..."
    if ! pgrep -f "ollama serve" > /dev/null; then
        ollama serve &
        OLLAMA_PID=$!
        sleep 5
        echo "✅ Ollama 服務已啟動 (PID: $OLLAMA_PID)"
    else
        echo "✅ Ollama 服務已在運行"
    fi
    
    # 下載 LLaVA 模型
    echo "📥 下載 LLaVA 模型 (這可能需要幾分鐘)..."
    ollama pull llava:latest
    
    # 驗證安裝
    echo "🧪 驗證 Ollama 安裝..."
    if ollama list | grep -q "llava"; then
        echo "✅ LLaVA 模型安裝成功"
        
        # 設置環境變數
        echo "🔧 設置環境變數..."
        echo "export OLLAMA_API_URL=\"http://localhost:11434\"" >> ~/.bashrc
        echo "export OLLAMA_MODEL=\"llava:latest\"" >> ~/.bashrc
        
        if [ -f ~/.zshrc ]; then
            echo "export OLLAMA_API_URL=\"http://localhost:11434\"" >> ~/.zshrc
            echo "export OLLAMA_MODEL=\"llava:latest\"" >> ~/.zshrc
        fi
        
        export OLLAMA_API_URL="http://localhost:11434"
        export OLLAMA_MODEL="llava:latest"
        
    else
        echo "❌ LLaVA 模型安裝失敗"
        exit 1
    fi
    
elif [ "$VLM_PROVIDER" = "moondream" ]; then
    echo ""
    echo "🌙 設置 Moondream..."
    
    # 安裝 Transformers 和相關依賴
    echo "📥 安裝 Transformers 依賴..."
    pip install transformers torch accelerate
    
    # 創建模型目錄
    echo "📁 創建模型目錄..."
    mkdir -p models
    
    # 下載 Moondream 模型
    echo "📥 下載 Moondream 模型..."
    cd models
    if [ ! -d "moondream2" ]; then
        git clone https://huggingface.co/vikhyatk/moondream2
    else
        echo "✅ Moondream 模型已存在"
    fi
    cd ..
    
    # 設置環境變數
    echo "🔧 設置環境變數..."
    MOONDREAM_PATH="$(pwd)/models/moondream2"
    echo "export MOONDREAM_MODEL_PATH=\"$MOONDREAM_PATH\"" >> ~/.bashrc
    
    if [ -f ~/.zshrc ]; then
        echo "export MOONDREAM_MODEL_PATH=\"$MOONDREAM_PATH\"" >> ~/.zshrc
    fi
    
    export MOONDREAM_MODEL_PATH="$MOONDREAM_PATH"
    
    # 檢查 CUDA 可用性
    if python3 -c "import torch; print(torch.cuda.is_available())" 2>/dev/null | grep -q "True"; then
        echo "✅ 檢測到 CUDA，啟用 GPU 加速"
        echo "export CUDA_AVAILABLE=\"true\"" >> ~/.bashrc
        if [ -f ~/.zshrc ]; then
            echo "export CUDA_AVAILABLE=\"true\"" >> ~/.zshrc
        fi
        export CUDA_AVAILABLE="true"
    else
        echo "ℹ️  未檢測到 CUDA，使用 CPU 推理"
        echo "export CUDA_AVAILABLE=\"false\"" >> ~/.bashrc
        if [ -f ~/.zshrc ]; then
            echo "export CUDA_AVAILABLE=\"false\"" >> ~/.zshrc
        fi
        export CUDA_AVAILABLE="false"
    fi
    
elif [ "$VLM_PROVIDER" = "deps_only" ]; then
    echo ""
    echo "📦 僅安裝基本依賴..."
    echo "請參考 LOCAL_VLM_SETUP.md 手動配置 VLM 提供者"
fi

# 運行測試
echo ""
echo "🧪 運行系統測試..."

# 測試螢幕擷取
echo "測試螢幕擷取..."
if python3 -c "from src.capture.capture import ScreenCapture; sc = ScreenCapture(); print('✅ 螢幕擷取正常')" 2>/dev/null; then
    echo "✅ 螢幕擷取測試通過"
else
    echo "⚠️  螢幕擷取測試失敗，可能需要設置 DISPLAY 環境變數"
fi

# 測試 VLM (如果已安裝)
if [ "$VLM_PROVIDER" != "deps_only" ]; then
    echo "測試 VLM 連接..."
    if [ "$VLM_PROVIDER" = "ollama" ]; then
        if python3 -m src.main --vlm-status --vlm ollama 2>/dev/null | grep -q "可用"; then
            echo "✅ Ollama VLM 測試通過"
        else
            echo "⚠️  Ollama VLM 測試失敗，請檢查服務狀態"
        fi
    elif [ "$VLM_PROVIDER" = "moondream" ]; then
        if python3 -m src.main --vlm-status --vlm moondream 2>/dev/null | grep -q "可用"; then
            echo "✅ Moondream VLM 測試通過"
        else
            echo "⚠️  Moondream VLM 測試失敗，請檢查模型路徑"
        fi
    fi
fi

echo ""
echo "🎉 設置完成！"
echo "================"

if [ "$VLM_PROVIDER" = "ollama" ]; then
    echo "📋 Ollama 使用說明:"
    echo "   • Ollama 服務正在背景運行"
    echo "   • 使用 'ollama list' 查看已安裝模型"
    echo "   • 使用 'ollama serve' 手動啟動服務"
    echo ""
    echo "🚀 快速測試:"
    echo "   python -m src.main --test-vlm --vlm ollama"
    
elif [ "$VLM_PROVIDER" = "moondream" ]; then
    echo "📋 Moondream 使用說明:"
    echo "   • 模型已下載到 ./models/moondream2"
    echo "   • CUDA 狀態: $CUDA_AVAILABLE"
    echo ""
    echo "🚀 快速測試:"
    echo "   python -m src.main --test-vlm --vlm moondream"
    
elif [ "$VLM_PROVIDER" = "deps_only" ]; then
    echo "📋 後續步驟:"
    echo "   • 參考 LOCAL_VLM_SETUP.md 設置 VLM 提供者"
    echo "   • 或重新運行此腳本選擇特定提供者"
fi

echo ""
echo "📚 完整文檔: LOCAL_VLM_SETUP.md"
echo "🧪 運行測試: ./run_tests.sh"
echo "🎮 開始使用: python -m src.main --window \"PokerStars\" --vlm $VLM_PROVIDER"
echo ""
echo "如需幫助，請查看專案文檔或提交 issue"
