# 🎯 百炼应用版服务器使用指南

这是使用**阿里云百炼应用API**的ESP32智能语音助手服务器，支持自定义智能体应用和多轮对话。

---

## 🌟 功能特点

✅ **语音识别（ASR）** - 使用Paraformer实时语音识别模型  
✅ **智能对话** - 调用百炼应用API，支持自定义智能体  
✅ **多轮对话** - 自动维护session_id，实现连续对话  
✅ **语音合成（TTS）** - 使用CosyVoice生成自然语音  
✅ **流式传输** - 边下载边播放，降低延迟

---

## 📦 快速开始

### 第1步：安装依赖

```bash
cd examples/speech_commands_recognition_with_llm/server

# 安装Python依赖
pip install websockets pydub dashscope numpy scipy
```

### 第2步：配置API密钥和应用ID

#### 方法A：设置环境变量（推荐）

```bash
# Linux/Mac
export DASHSCOPE_API_KEY='sk-3c373c69431947e781a68fd9dad86ccd'
export BAILIAN_APP_ID='c897a3567b374b839bb0b1974aebc548'

# Windows PowerShell
$env:DASHSCOPE_API_KEY='sk-3c373c69431947e781a68fd9dad86ccd'
$env:BAILIAN_APP_ID='c897a3567b374b839bb0b1974aebc548'

# Windows CMD
set DASHSCOPE_API_KEY=sk-3c373c69431947e781a68fd9dad86ccd
set BAILIAN_APP_ID=c897a3567b374b839bb0b1974aebc548
```

#### 方法B：修改代码（不推荐）

编辑 `server_bailian.py` 第141-142行：

```python
self.api_key = os.environ.get("DASHSCOPE_API_KEY", "你的API密钥")
self.app_id = os.environ.get("BAILIAN_APP_ID", "你的应用ID")
```

### 第3步：运行服务器

```bash
python server_bailian.py
```

你会看到类似输出：

```
============================================================
ESP32音频WebSocket服务器 - 百炼应用版
============================================================
可用的连接地址:
  - ws://192.168.1.100:8888
  - ws://127.0.0.1:8888

响应模式: 百炼应用 + 语音识别 + 语音合成
应用ID: c897a3567b374b839bb0b1974aebc548
ASR模型: paraformer-realtime-v2
TTS模型: cosyvoice-v1 (音色: longxiaochun)
============================================================

等待ESP32连接...
```

---

## 🔧 ESP32端配置

### 修改WiFi和服务器地址

编辑 `examples/speech_commands_recognition_with_llm/main/main.cc` 第77-82行：

```cpp
// 📡 网络配置（请根据您的实际情况修改）
#define WIFI_SSID "你的WiFi名称"
#define WIFI_PASS "你的WiFi密码"

// 🌐 WebSocket服务器配置
#define WS_URI "ws://192.168.1.100:8888"  // 改为服务器显示的IP地址
```

### 编译并烧录ESP32

```bash
cd examples/speech_commands_recognition_with_llm

# 配置项目
idf.py menuconfig
# 选择唤醒词模型：ESP Speech Recognition → Load Multiple Wake Words
# 选择 "CONFIG_SR_WN_WN9_NIHAOXIAOZHI_TTS" (你好小智)

# 编译
idf.py build

# 烧录
idf.py flash

# 查看日志
idf.py monitor
```

---

## 🎮 完整工作流程

```
┌────────────────────────────────────────────────────────┐
│ 1. 用户说"你好小智"                                    │
│    ↓                                                   │
│ 2. ESP32检测到唤醒词，播放欢迎音频                     │
│    ↓                                                   │
│ 3. ESP32开始录音，实时发送音频到服务器                 │
│    ↓                                                   │
│ 4. 用户说话结束（VAD检测到静音）                       │
│    ↓                                                   │
│ 5. 服务器保存录音文件                                  │
│    ↓                                                   │
│ 6. Paraformer语音识别 → 文本                           │
│    示例: "今天天气怎么样？"                            │
│    ↓                                                   │
│ 7. 调用百炼应用API（支持多轮对话）                     │
│    - 第一次: session_id = None                        │
│    - 后续: 使用上次的session_id                       │
│    ↓                                                   │
│ 8. 百炼应用返回回复文本                                │
│    示例: "今天是晴天，温度25度，适合出门。"            │
│    ↓                                                   │
│ 9. CosyVoice语音合成 → PCM音频                        │
│    ↓                                                   │
│10. 流式发送音频给ESP32（每块3200字节 ≈ 200ms）        │
│    ↓                                                   │
│11. ESP32边接收边播放                                   │
│    ↓                                                   │
│12. 播放完成后，进入连续对话模式                        │
│    - 10秒内可继续说话，无需唤醒词                     │
│    - 支持多轮对话（自动维护session_id）               │
│    - 说"拜拜"退出对话                                 │
└────────────────────────────────────────────────────────┘
```

---

## 🎨 多轮对话示例

```
用户: "你好小智"
ESP32: [播放欢迎音频]

用户: "你是谁？"
AI: "我是小智，你的智能语音助手。"
[session_id: abc123]

用户: "你有什么技能？"  ← 自动使用session_id: abc123
AI: "我可以帮你查天气、讲笑话、聊天等。"
[session_id: abc123]

用户: "帮我开灯"  ← 本地命令，立即执行
ESP32: [LED灯点亮，播放确认音频]

用户: "拜拜"
ESP32: [播放再见音频，退出对话]
```

---

## 🔊 修改TTS音色

编辑 `server_bailian.py` 第45行：

```python
TTS_VOICE = "longxiaochun"  # 可选音色：

# 中文音色：
# - longxiaochun（龙小春，女声，活泼）
# - longyaoxiang（龙瑶香，女声，温柔）
# - longxiaobo（龙小博，男声，稳重）
# - longjing（龙晶，女声，知性）
# - longwan（龙婉，女声，亲切）
# - longxuan（龙萱，女声，甜美）

# 英文音色：
# - stella（女声）
# - male（男声）
```

---

## 📝 自定义百炼应用

### 1. 创建百炼应用

访问：https://bailian.console.aliyun.com/

1. 点击"创建应用"
2. 选择"智能体应用"
3. 配置：
   - 应用名称：如"小智助手"
   - 模型：选择qwen-plus或qwen-turbo
   - 系统提示词：自定义AI的角色和行为
   - 工具配置：添加自定义工具（如天气查询、智能家居控制）

### 2. 获取应用ID

创建完成后，在应用详情页面找到**应用ID**（app_id），复制并配置到服务器。

### 3. 配置系统提示词示例

```markdown
你是小智，一个智能语音助手。你的特点：
- 回答简洁明了，每次回复不超过50字
- 语气亲切友好，像朋友一样
- 擅长日常对话、天气查询、讲笑话
- 可以控制智能家居设备

回答格式要求：
- 直接回答问题，不要解释过程
- 避免使用专业术语
- 使用口语化表达
```

---

## 🐛 常见问题

### Q1: 服务器报错 "未安装 dashscope"

**解决方案：**
```bash
pip install dashscope
```

### Q2: ESP32连不上服务器

**检查清单：**
1. ESP32和电脑在同一WiFi网络下
2. 防火墙允许8888端口
3. main.cc中的WS_URI使用正确的IP地址
4. 服务器显示的IP地址可以在浏览器访问

### Q3: 语音识别失败

**可能原因：**
1. 录音时间太短（<0.5秒）
2. 环境噪音太大
3. 麦克风连接不良

**解决方案：**
- 在安静环境测试
- 检查INMP441接线
- 说话清晰，距离麦克风20-50cm

### Q4: AI不回复或回复慢

**可能原因：**
1. API密钥或应用ID错误
2. 网络连接问题
3. 百炼应用配置问题

**解决方案：**
```bash
# 检查API密钥
curl -X POST https://dashscope.aliyuncs.com/api/v1/services/aigc/application/call \
  -H "Authorization: Bearer sk-你的密钥" \
  -H "Content-Type: application/json" \
  -d '{
    "app_id": "你的应用ID",
    "prompt": "测试"
  }'
```

### Q5: 音频有杂音或卡顿

**解决方案：**
1. 检查WiFi信号强度
2. 确保ESP32供电充足
3. 调整流式传输块大小（server_bailian.py 第371行）

---

## 📊 日志说明

### 服务器日志

```
🔗 新的客户端连接: 192.168.1.200
🎉 [192.168.1.200] 检测到唤醒词！
🎤 [192.168.1.200] 开始录音...
   📤 接收音频块: 3200 字节
✅ [192.168.1.200] 录音结束
📊 [192.168.1.200] 音频总大小: 51200 字节 (1.60秒)
✅ 音频保存成功:
   时长: 1.60 秒
   大小: 50.0 KB
✅ [192.168.1.200] 音频已保存: user_records/recording_20260122_143025.mp3
🎤 开始语音识别...
🗣️  用户说: 今天天气怎么样
🤖 调用百炼应用...
💬 AI回复: 今天是晴天，温度25度，适合出门。
📝 会话ID: session_abc123xyz
🔊 开始语音合成: 今天是晴天，温度25度，适合出门。
✅ 语音合成成功，音频大小: 76800 字节
🌊 开始流式发送音频: 总大小 76800 字节, 分 24 块
   → 发送音频块 1/24: 3200 字节
   → 发送音频块 2/24: 3200 字节
   ...
✅ 音频发送完成，总计: 76800 字节
```

### ESP32日志

```
🔗 WebSocket已连接
🎉 检测到唤醒词 '你好小智'！
播放欢迎音频...
开始录音，请说话...
VAD检测到用户说话结束，录音长度: 1.60 秒
发送录音结束事件
等待服务器响应音频...
收到WebSocket二进制数据，长度: 3200 字节
🎵 开始流式音频播放
添加流式音频块: 3200 字节
...
收到ping包，结束流式播放
进入连续对话模式，请在10秒内继续说话...
💡 提示：1) 可以继续提问 2) 说"帮我开/关灯" 3) 说"拜拜"结束
```

---

## 🎯 性能优化建议

### 1. 降低延迟

```python
# server_bailian.py

# 减小流式传输块大小（更频繁发送，延迟更低）
chunk_size = 1600  # 原来3200，改为1600（约100ms）

# 去掉发送延迟
# await asyncio.sleep(0.01)  # 注释掉这行
```

### 2. 提高音质

```python
# 使用更高质量的TTS音色
TTS_VOICE = "longyaoxiang"  # 温柔女声，音质更自然

# 或者使用英文音色
TTS_VOICE = "stella"  # 英文女声
```

### 3. 支持流式对话（实验性）

```python
# 调用百炼应用时启用流式输出
response = Application.call(
    api_key=self.api_key,
    app_id=self.app_id,
    prompt=prompt,
    session_id=session_id,
    stream=True,  # 启用流式
    incremental_output=True  # 增量输出
)

# 流式处理响应
response_text = ""
for chunk in response:
    if chunk.status_code == HTTPStatus.OK:
        delta_text = chunk.output.text
        response_text += delta_text
        print(delta_text, end='', flush=True)
```

---

## 📚 相关文档

- [阿里云百炼应用文档](https://help.aliyun.com/zh/model-studio/developer-reference/use-qwen-by-calling-api)
- [Paraformer语音识别文档](https://help.aliyun.com/zh/dashscope/developer-reference/paraformer-realtime-v2)
- [CosyVoice语音合成文档](https://help.aliyun.com/zh/dashscope/developer-reference/cosyvoice-overview)
- [ESP32音频开发指南](../README.md)

---

## 🎉 完成！

现在你已经成功配置了百炼应用版的ESP32智能语音助手！

享受与你的AI助手对话吧！🚀
