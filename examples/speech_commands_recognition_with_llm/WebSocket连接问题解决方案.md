# 🔧 WebSocket 连接问题解决方案

## 📋 问题描述

ESP32 报错：
```
E (2208) esp-tls: [sock=54] delayed connect error: Connection reset by peer
E (2218) transport_ws: Error connecting to host 127.0.0.1:8888
```

## 🎯 根本原因

**127.0.0.1 是回环地址**，ESP32 连接这个地址相当于连接它自己，而不是您的电脑！

## ✅ 已修复的问题

### 1. 服务器编码问题（已修复）
**问题**：Windows 系统下 Python 输出 emoji 导致编码错误  
**解决**：在 `server_bailian.py` 中添加了 UTF-8 编码支持

### 2. WebSocket 地址配置错误（已修复）
**问题**：ESP32 配置的是 `ws://127.0.0.1:8888`  
**解决**：已改为您的电脑实际 IP：`ws://192.168.10.227:8888`

## 🚀 下一步操作

### 步骤 1：重新编译并烧录 ESP32

```bash
# 进入项目目录
cd c:\work\xiaozhi\xiaozhi-replica\xiaozhi-replica\examples\speech_commands_recognition_with_llm

# 编译固件
idf.py build

# 烧录到 ESP32
idf.py flash

# 打开串口监视器查看日志
idf.py monitor
```

### 步骤 2：确认服务器正在运行

服务器已经在运行（终端 4），显示：
```
等待ESP32连接...
可用的连接地址:
  - ws://192.168.10.227:8888
  - ws://127.0.0.1:8888
```

**如果服务器停止了，重新启动：**
```bash
cd c:\work\xiaozhi\xiaozhi-replica\xiaozhi-replica\examples\speech_commands_recognition_with_llm\server
python server_bailian.py
```

### 步骤 3：验证连接

**ESP32 日志应该显示：**
```
I (2194) 语音识别: 正在连接WebSocket服务器...
I (2199) WebSocketClient: 🌐 正在连接WebSocket服务器: ws://192.168.10.227:8888
I (2350) WebSocketClient: 🔗 WebSocket已连接
I (2355) 语音识别: ✅ WebSocket已连接
```

**服务器日志应该显示：**
```
🔗 新的客户端连接: 192.168.1.XXX
```

## ❓ 如果还有问题

### 问题 1：防火墙阻止连接

**Windows 防火墙设置：**
1. 控制面板 → Windows Defender 防火墙
2. 高级设置 → 入站规则
3. 新建规则 → 端口 → TCP → 8888
4. 允许连接

**或者临时关闭防火墙测试：**
```powershell
# 以管理员身份运行 PowerShell
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled False
```

### 问题 2：IP 地址变化

如果电脑 IP 地址变了，需要：

1. **查看新的 IP 地址**（服务器启动时会显示）
2. **修改 ESP32 配置**：
   ```cpp
   // main/main.cc 第 82 行
   #define WS_URI "ws://新的IP地址:8888"
   ```
3. **重新编译烧录**

### 问题 3：WiFi 连接问题

确认 ESP32 和电脑在**同一个 WiFi 网络**下：
- ESP32 WiFi：三花淡奶
- 电脑 WiFi：应该也连接到"三花淡奶"

### 问题 4：端口被占用

如果看到"端口 8888 被占用"错误：

**查找占用的进程：**
```powershell
netstat -ano | findstr :8888
```

**结束进程：**
```powershell
taskkill /PID <进程ID> /F
```

**或者修改端口号：**
```python
# server_bailian.py 第 74 行
WS_PORT = 8889  # 改成其他端口

# main.cc 第 82 行
#define WS_URI "ws://192.168.10.227:8889"  // 同步修改
```

## 📊 连接验证清单

- [x] 服务器已启动（终端显示"等待ESP32连接..."）
- [x] 服务器 IP 地址已记录（192.168.10.227）
- [x] ESP32 代码中 WS_URI 已修改为正确 IP
- [ ] ESP32 已重新编译烧录
- [ ] ESP32 和电脑在同一 WiFi 下
- [ ] 防火墙已允许 8888 端口
- [ ] ESP32 串口日志显示"WebSocket已连接"
- [ ] 服务器日志显示"新的客户端连接"

## 🎉 成功标志

当一切正常时，您应该看到：

1. **ESP32 串口输出：**
   ```
   ✅ WiFi连接成功: 三花淡奶
   🏠 获得IP地址:192.168.10.XXX
   🔗 WebSocket已连接
   请对着麦克风说出唤醒词 '你好小智'
   ```

2. **服务器控制台输出：**
   ```
   🔗 新的客户端连接: 192.168.10.XXX
   ```

3. **测试语音交互：**
   - 说"你好小智" → 播放欢迎音频
   - 说"帮我开灯" → LED 点亮
   - 说"拜拜" → 退出对话

## 🛠️ 常用命令速查

```bash
# ========== ESP32 相关 ==========
# 编译
idf.py build

# 烧录
idf.py flash

# 监视串口
idf.py monitor

# 一键完成（编译+烧录+监视）
idf.py flash monitor

# 清理重新编译
idf.py fullclean
idf.py build

# ========== 服务器相关 ==========
# 启动服务器
cd c:\work\xiaozhi\xiaozhi-replica\xiaozhi-replica\examples\speech_commands_recognition_with_llm\server
python server_bailian.py

# 检查端口占用
netstat -ano | findstr :8888

# 查看本机 IP
ipconfig

# ========== 网络测试 ==========
# 从电脑 ping ESP32
ping 192.168.10.XXX

# 测试端口连通性
Test-NetConnection -ComputerName 192.168.10.227 -Port 8888
```

## 📚 相关文档

- [完整启动指南](server/完整启动指南.md)
- [README](README.md)
- [百炼应用说明](server/README_BAILIAN.md)

---

**问题解决时间**: 2026-01-22  
**修改的文件**:
1. `server/server_bailian.py` - 添加 UTF-8 编码支持
2. `main/main.cc` - 修正 WebSocket 服务器地址

**下次遇到类似问题**，请检查：
1. 服务器是否在运行
2. IP 地址是否正确（不要使用 127.0.0.1）
3. ESP32 和电脑是否在同一网络
4. 防火墙是否允许连接
