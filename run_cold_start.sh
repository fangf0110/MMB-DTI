#!/bin/bash

# 1. 设置 Hugging Face 镜像
export HF_ENDPOINT=https://hf-mirror.com

# 2. 读取参数
RAW_MODEL=${1:-mamba_bilstm}
MODEL=$(echo "$RAW_MODEL" | tr '[:upper:]' '[:lower:]') # 强制转换为小写
DATASET=${2:-Davis}        # 第2个参数: 数据集名称 (默认 Davis)
SPLIT=${3:-Cold-Drug}      # 第3个参数: 冷启动设置名称 (Cold-Drug, Cold-Target, Cold-Both)

# 自动拼接冷启动数据路径
TRAIN_PATH="./data/cold_start_splits/${DATASET}/${SPLIT}/train.txt"
TEST_PATH="./data/cold_start_splits/${DATASET}/${SPLIT}/test.txt"
LOG_FILE="${DATASET}_${MODEL}_${SPLIT}_nohup.log"

echo "=================================================="
echo "   Cold-Start Persistent Training Launcher"
echo "   Model:    $MODEL"
echo "   Dataset:  $DATASET"
echo "   Split:    $SPLIT"
echo "   Log:      $LOG_FILE"
echo "=================================================="

# 3. 后台运行
rm -f patch_manual.py patch_super_optimize.py

nohup python -u run.py train \
  --data "$TRAIN_PATH" \
  --test_data "$TEST_PATH" \
  --dataset_name "${DATASET}_${SPLIT}" \
  --model_name "$MODEL" \
  --epochs 50 \
  --batch_size 64 \
  --lr 0.0001 \
  > "$LOG_FILE" 2>&1 &

PID=$!
echo "Process started in background. PID: $PID"
echo "To watch progress, run:"
echo "  tail -f $LOG_FILE"
echo "To stop, run:"
echo "  kill $PID"
echo "=================================================="
