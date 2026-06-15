# ============================================
# AI创作工作台 - ComfyUI Dockerfile
# ============================================

FROM nvidia/cuda:12.4.0-runtime-ubuntu22.04

LABEL maintainer="AI Creation Workbench"
LABEL description="ComfyUI 服务 - AI 图像生成引擎"

# 设置环境变量
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV COMFYUI_ROOT=/workspace/ComfyUI
ENV COMFYUI_MODELS=/workspace/ComfyUI/models
ENV COMFYUI_OUTPUT=/workspace/output
ENV COMFYUI_WORKFLOWS=/workspace/workflows

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    wget \
    curl \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    python3.11 \
    python3.11-venv \
    python3.11-dev \
    python3-pip \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# 创建 python 别名
RUN ln -sf /usr/bin/python3.11 /usr/bin/python && \
    ln -sf /usr/bin/python3.11 /usr/bin/python3

# 升级 pip
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# 安装 PyTorch (CUDA 12.4)
RUN pip install --no-cache-dir \
    torch==2.4.0 \
    torchvision==0.19.0 \
    torchaudio==2.4.0 \
    --index-url https://download.pytorch.org/whl/cu124

# 克隆 ComfyUI
WORKDIR /workspace
RUN git clone https://github.com/comfyanonymous/ComfyUI.git && \
    cd ComfyUI && \
    git checkout master

# 安装 ComfyUI 依赖
WORKDIR ${COMFYUI_ROOT}
RUN pip install --no-cache-dir -r requirements.txt

# 安装常用自定义节点依赖
RUN pip install --no-cache-dir \
    opencv-python-headless \
    scikit-image \
    scipy \
    imageio \
    numba \
    transformers \
    accelerate \
    diffusers \
    safetensors \
    omegaconf \
    kornia \
    lpips \
    insightface \
    onnxruntime-gpu

# 安装 ComfyUI Manager
RUN git clone https://github.com/ltdrdata/ComfyUI-Manager.git custom_nodes/ComfyUI-Manager

# 安装常用自定义节点
RUN cd custom_nodes && \
    # ControlNet 辅助预处理器
    git clone https://github.com/Fannovel16/comfyui_controlnet_aux.git && \
    cd comfyui_controlnet_aux && \
    pip install --no-cache-dir -r requirements.txt && \
    cd .. && \
    # 效率节点
    git clone https://github.com/jags111/efficiency-nodes-comfyui.git && \
    cd efficiency-nodes-comfyui && \
    pip install --no-cache-dir -r requirements.txt && \
    cd .. && \
    # IPAdapter
    git clone https://github.com/cubiq/ComfyUI_IPAdapter_plus.git && \
    # 视频助手
    git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git && \
    cd ComfyUI-VideoHelperSuite && \
    pip install --no-cache-dir -r requirements.txt && \
    cd .. && \
    # WAS Node Suite
    git clone https://github.com/WASasquatch/was-node-suite-comfyui.git && \
    cd was-node-suite-comfyui && \
    pip install --no-cache-dir -r requirements.txt && \
    cd ..

# 创建模型目录结构
RUN mkdir -p ${COMFYUI_MODELS}/checkpoints && \
    mkdir -p ${COMFYUI_MODELS}/vae && \
    mkdir -p ${COMFYUI_MODELS}/clip && \
    mkdir -p ${COMFYUI_MODELS}/loras && \
    mkdir -p ${COMFYUI_MODELS}/controlnet && \
    mkdir -p ${COMFYUI_MODELS}/upscale_models && \
    mkdir -p ${COMFYUI_MODELS}/embeddings && \
    mkdir -p ${COMFYUI_MODELS}/unet && \
    mkdir -p ${COMFYUI_MODELS}/clip_vision && \
    mkdir -p ${COMFYUI_MODELS}/ipadapter && \
    mkdir -p ${COMFYUI_MODELS}/insightface && \
    mkdir -p ${COMFYUI_OUTPUT} && \
    mkdir -p ${COMFYUI_WORKFLOWS}

# 复制工作流文件
COPY workflows/ ${COMFYUI_WORKFLOWS}/

# 创建模型下载脚本
RUN echo '#!/bin/bash\n\
# 模型下载脚本 - 在容器启动后运行\n\
echo "ComfyUI 模型下载工具"\n\
echo "请手动下载以下模型到对应目录:"\n\
echo ""\n\
echo "Checkpoints:"\n\
echo "  SD3.5 Large: ${COMFYUI_MODELS}/checkpoints/sd3.5_large.safetensors"\n\
echo "  Flux Dev:    ${COMFYUI_MODELS}/checkpoints/flux_dev.safetensors"\n\
echo ""\n\
echo "VAE:"\n\
echo "  SD3.5 VAE:   ${COMFYUI_MODELS}/vae/"\n\
echo "  Flux VAE:    ${COMFYUI_MODELS}/vae/"\n\
echo ""\n\
echo "CLIP:"\n\
echo "  T5 XXL:      ${COMFYUI_MODELS}/clip/"\n\
echo "  CLIP-L:      ${COMFYUI_MODELS}/clip/"\n\
echo "  CLIP-G:      ${COMFYUI_MODELS}/clip/"\n\
' > /usr/local/bin/download-models.sh && chmod +x /usr/local/bin/download-models.sh

# 创建启动脚本
RUN echo '#!/bin/bash\n\
set -e\n\
echo "========================================"\n\
echo "  AI创作工作台 - ComfyUI 服务"\n\
echo "========================================"\n\
echo ""\n\
echo "ComfyUI 根目录: ${COMFYUI_ROOT}"\n\
echo "模型目录:       ${COMFYUI_MODELS}"\n\
echo "输出目录:       ${COMFYUI_OUTPUT}"\n\
echo "工作流目录:     ${COMFYUI_WORKFLOWS}"\n\
echo ""\n\
# 启动 ComfyUI\n\
cd ${COMFYUI_ROOT}\n\
exec python main.py \\\n\
    --listen 0.0.0.0 \\\n\
    --port 8188 \\\n\
    --output-directory ${COMFYUI_OUTPUT} \\\n\
    --input-directory ${COMFYUI_OUTPUT} \\\n\
    --enable-cors-header \\\n\
    --disable-auto-launch \\\n\
    --use-pytorch-cross-attention\n\
' > /usr/local/bin/start-comfyui.sh && chmod +x /usr/local/bin/start-comfyui.sh

# 暴露端口
EXPOSE 8188

# 数据卷
VOLUME ["${COMFYUI_MODELS}", "${COMFYUI_OUTPUT}", "${COMFYUI_WORKFLOWS}"]

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8188/system_stats || exit 1

# 启动命令
CMD ["/usr/local/bin/start-comfyui.sh"]
