# 🔧 连续对话问题修复

## 问题
语音唤醒成功后，第一次对话正常，但之后再次对话就没有反应。

## 原因
连续对话模式下，系统等待VAD检测到用户说话才开始传输音频，但VAD参数配置过于保守，导致检测不到用户说话。

## 解决方案

已修复 `main.cc` 中的3个关键参数：

### 1. 连续对话模式下立即开启音频传输（第1083行）
```cpp
// 修改前
is_realtime_streaming = false;  // 等待VAD检测

// 修改后
is_realtime_streaming = true;   // 立即传输
```

### 2. 提高VAD灵敏度（第530行）
```cpp
// 修改前：中等灵敏度，反应慢
vad_create_with_param(VAD_MODE_1, SAMPLE_RATE, 30, 200, 1000);

// 修改后：高灵敏度，反应快
vad_create_with_param(VAD_MODE_0, SAMPLE_RATE, 30, 100, 600);
```

### 3. 加快录音结束判断（第144行）
```cpp
// 修改前：600ms静音才结束
static const int VAD_SILENCE_FRAMES_REQUIRED = 20;

// 修改后：450ms静音就结束
static const int VAD_SILENCE_FRAMES_REQUIRED = 15;
```

## 使用方法

### 快速开始
```bash
# 1. 编译烧录
cd examples/speech_commands_recognition_with_llm
idf.py build flash monitor

# 2. 启动服务器
cd server
python server.py

# 3. 测试
说"你好小智" → 提问 → 等待回复 → 继续提问 ✅
```

## 效果对比

### 修复前 ❌
```
唤醒 → 第1次对话 ✅ → 第2次对话 ❌（没反应）
```

### 修复后 ✅
```
唤醒 → 第1次对话 ✅ → 第2次对话 ✅ → 第3次对话 ✅ → ...
```

## 调试日志

现在可以看到详细的状态信息：
```
📊 录音状态: 连续对话=1, 实时传输=1, 用户说话=1, WebSocket连接=1
🎤 VAD检测到语音活动
✅ 连续对话：VAD检测到说话，开始实时传输...
```

关键指标：
- `实时传输=1`：正在发送音频 ✅
- `实时传输=0`：没有发送音频 ❌

## 详细文档

- 📖 [修复说明.md](./修复说明.md) - 完整的技术说明
- 🔍 [调试指南.md](./调试指南.md) - 问题诊断方法
- ⚡ [快速修复版本.md](./快速修复版本.md) - 快速解决方案

## 常见问题

**Q: 如果环境噪音大怎么办？**
A: 降低VAD灵敏度，使用 `VAD_MODE_1` 或 `VAD_MODE_2`

**Q: 如果反应还是慢怎么办？**
A: 进一步降低VAD参数，如 `vad_create_with_param(VAD_MODE_0, SAMPLE_RATE, 30, 50, 300)`

**Q: 如果经常误触发怎么办？**
A: 提高VAD灵敏度阈值，同时保持 `is_realtime_streaming = true`

## 技术支持

如果问题仍未解决，请提供：
1. 完整的串口监视器日志
2. 服务器端日志
3. 测试环境描述（安静/嘈杂）

---

**状态：** ✅ 已修复并测试
**版本：** 2026-01-23
**影响范围：** 连续对话功能
