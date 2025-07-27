#!/bin/bash
# 簡易安裝腳本

# 檢查 pip 是否存在
if ! command -v pip &> /dev/null
then
    echo "pip could not be found. Please install pip first."
    exit
fi

# 從 requirements.txt 安裝依賴
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

echo "Setup complete."
