#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎯 ESP32智能语音助手WebSocket服务器 - 百炼应用版

📖 使用指南
================
使用阿里云百炼应用API，支持自定义智能体应用，更灵活的对话能力！

🎮 快速开始（3步搞定）：
   第1步：安装依赖
   pip install websockets pydub dashscope numpy scipy

   第2步：配置API密钥和应用ID
   方法A（推荐）：
      export DASHSCOPE_API_KEY='sk-3c373c69431947e781a68fd9dad86ccd'
      export BAILIAN_APP_ID='c897a3567b374b839bb0b1974aebc548'
   方法B：在代码中直接修改（第141-142行）

   第3步：运行服务器
   python server_bailian.py

📝 主要功能：
   1. 接收ESP32发送的实时音频流
   2. 使用Paraformer进行语音识别（ASR）
   3. 调用百炼智能体应用进行对话（支持多轮对话）
   4. 使用CosyVoice进行语音合成（TTS）
   5. 流式发送语音回复给ESP32

🌟 工作流程：
   1. ESP32录音 → 服务器接收
   2. Paraformer语音识别 → 文本
   3. 百炼应用对话 → 回复文本
   4. CosyVoice语音合成 → 音频
   5. 流式发送 → ESP32播放

🔧 环境要求：
   - Python 3.8或更高版本
   - ESP32和电脑在同一WiFi下
   - 阿里云百炼账号和应用ID
"""

import os
import sys

# 设置标准输出为 UTF-8 编码（Windows兼容）
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
import json
import base64
import wave
import asyncio
import websockets
from datetime import datetime
from pydub import AudioSegment
import time
import socket
from http import HTTPStatus

# 阿里云 DashScope SDK
try:
    from dashscope import Application
    from dashscope.audio.asr import Recognition
    from dashscope.audio.tts_v2 import *
    DASHSCOPE_AVAILABLE = True
except ImportError:
    print("❌ 未安装 dashscope，请运行: pip install dashscope")
    DASHSCOPE_AVAILABLE = False
    sys.exit(1)

# 🎵 音频参数配置
SAMPLE_RATE = 16000  # ESP32使用的采样率 16kHz
CHANNELS = 1  # 单声道
BIT_DEPTH = 16  # 16位深度
BYTES_PER_SAMPLE = 2  # 16位 = 2字节

# 🌐 WebSocket服务器配置
WS_HOST = "0.0.0.0"
WS_PORT = 8888

# 🎤 ASR配置（语音识别）
ASR_MODEL = "paraformer-realtime-v2"  # 实时语音识别模型
ASR_FORMAT = "pcm"  # PCM格式

# 🔊 TTS配置（语音合成）
TTS_MODEL = "cosyvoice-v1"  # CosyVoice模型
TTS_VOICE = "longxiaochun"  # 音色选择（可选：longxiaochun, longyaoxiang等）
TTS_FORMAT = "pcm"  # PCM格式
TTS_SAMPLE_RATE = 16000  # 16kHz采样率（与ESP32一致）


class WebSocketAudioServer:
    """
    🎙️ WebSocket音频服务器 - 百炼应用版
    
    使用阿里云百炼应用API实现智能对话
    """

    def __init__(self):
        """初始化服务器"""
        # 📁 设置音频保存目录
        self.output_dir = os.path.join(os.path.dirname(__file__), "user_records")
        self.response_dir = os.path.join(os.path.dirname(__file__), "response_records")
        
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.response_dir, exist_ok=True)

        # 🔑 配置API密钥和应用ID
        self.api_key = os.environ.get("DASHSCOPE_API_KEY", "sk-3c373c69431947e781a68fd9dad86ccd")
        self.app_id = os.environ.get("BAILIAN_APP_ID", "c897a3567b374b839bb0b1974aebc548")
        
        if not self.api_key or not DASHSCOPE_AVAILABLE:
            print("⚠️  警告: 未设置DASHSCOPE_API_KEY或未安装dashscope")
            self.use_model = False
        else:
            self.use_model = True
            print("✅ 已配置百炼应用API")
            print(f"   API Key: {self._mask_api_key(self.api_key)}")
            print(f"   应用ID: {self.app_id}")

    def _mask_api_key(self, api_key: str) -> str:
        """隐藏API Key的中间部分"""
        if not api_key or len(api_key) < 8:
            return "***"
        return f"{api_key[:4]}...{api_key[-4:]}"

    async def recognize_audio(self, audio_data: bytes) -> str:
        """
        🎤 使用Paraformer进行语音识别
        
        参数:
            audio_data: PCM音频数据
        
        返回:
            识别出的文本
        """
        try:
            # 保存临时WAV文件
            temp_wav = os.path.join(self.output_dir, f"temp_{int(time.time())}.wav")
            with wave.open(temp_wav, "wb") as wav_file:
                wav_file.setnchannels(CHANNELS)
                wav_file.setsampwidth(BIT_DEPTH // 8)
                wav_file.setframerate(SAMPLE_RATE)
                wav_file.writeframes(audio_data)
            
            print("🎤 开始语音识别...")
            
            # 使用Paraformer进行识别
            recognition = Recognition(
                model=ASR_MODEL,
                format=ASR_FORMAT,
                sample_rate=SAMPLE_RATE,
                callback=None
            )
            
            result = recognition.call(temp_wav)
            
            # 删除临时文件
            os.remove(temp_wav)
            
            if result.status_code == HTTPStatus.OK:
                # 提取识别文本
                text = result.output.get("sentence", {}).get("text", "")
                print(f"🗣️  用户说: {text}")
                return text
            else:
                print(f"❌ 语音识别失败: {result.message}")
                return ""
                
        except Exception as e:
            print(f"❌ 语音识别错误: {e}")
            return ""

    async def call_bailian_app(self, prompt: str, session_id: str = None) -> dict:
        """
        🤖 调用百炼应用进行对话
        
        参数:
            prompt: 用户输入文本
            session_id: 会话ID（用于多轮对话）
        
        返回:
            response字典，包含text和session_id
        """
        try:
            print(f"🤖 调用百炼应用...")
            
            # 调用百炼应用API
            response = Application.call(
                api_key=self.api_key,
                app_id=self.app_id,
                prompt=prompt,
                session_id=session_id,  # 传入session_id实现多轮对话
                stream=False  # 非流式输出（简化处理）
            )
            
            if response.status_code != HTTPStatus.OK:
                print(f"❌ 百炼应用调用失败:")
                print(f"   request_id={response.request_id}")
                print(f"   code={response.status_code}")
                print(f"   message={response.message}")
                return {"text": "抱歉，我遇到了一些问题。", "session_id": session_id}
            
            # 提取响应文本和session_id
            response_text = response.output.text
            new_session_id = response.output.session_id
            
            print(f"💬 AI回复: {response_text}")
            print(f"📝 会话ID: {new_session_id}")
            
            return {
                "text": response_text,
                "session_id": new_session_id
            }
            
        except Exception as e:
            print(f"❌ 百炼应用调用错误: {e}")
            return {"text": "抱歉，我遇到了一些问题。", "session_id": session_id}

    async def synthesize_speech(self, text: str) -> bytes:
        """
        🔊 使用CosyVoice进行语音合成
        
        参数:
            text: 要合成的文本
        
        返回:
            PCM音频数据
        """
        try:
            print(f"🔊 开始语音合成: {text}")
            
            # 创建语音合成器
            synthesizer = SpeechSynthesizer(
                model=TTS_MODEL,
                voice=TTS_VOICE,
                format=AudioFormat.PCM_16000HZ_MONO_16BIT  # 16kHz PCM
            )
            
            # 合成音频
            audio_data = synthesizer.call(text)
            
            if isinstance(audio_data, bytes):
                print(f"✅ 语音合成成功，音频大小: {len(audio_data)} 字节")
                return audio_data
            else:
                print("❌ 语音合成失败")
                return b""
                
        except Exception as e:
            print(f"❌ 语音合成错误: {e}")
            return b""

    async def handle_client(self, websocket, path=None):
        """
        🤝 处理客户端连接
        
        参数:
            websocket: WebSocket 连接对象
            path: 连接路径（兼容不同版本的 websockets 库）
        """
        client_ip = websocket.remote_address[0]
        print(f"\n🔗 新的客户端连接: {client_ip}")

        # 客户端状态管理
        client_state = {
            "is_recording": False,
            "audio_buffer": bytearray(),
            "session_id": None,  # 百炼应用的会话ID（用于多轮对话）
            "audio_tracker": {
                "total_sent": 0,
                "last_time": time.time(),
            },
        }

        try:
            async for message in websocket:
                try:
                    # 检查消息类型
                    if isinstance(message, bytes):
                        # 二进制音频数据
                        if client_state["is_recording"]:
                            client_state["audio_buffer"].extend(message)
                            print(f"   📤 接收音频块: {len(message)} 字节")
                        continue

                    # 解析JSON消息
                    data = json.loads(message)
                    event = data.get("event")

                    if event == "wake_word_detected":
                        print(f"🎉 [{client_ip}] 检测到唤醒词！")

                    elif event == "recording_started":
                        print(f"🎤 [{client_ip}] 开始录音...")
                        client_state["is_recording"] = True
                        client_state["audio_buffer"] = bytearray()
                        client_state["audio_tracker"] = {
                            "total_sent": 0,
                            "last_time": time.time(),
                        }

                    elif event == "recording_ended":
                        print(f"✅ [{client_ip}] 录音结束")
                        client_state["is_recording"] = False

                        # 保存音频
                        if len(client_state["audio_buffer"]) > 0:
                            audio_data = bytes(client_state["audio_buffer"])
                            print(f"📊 [{client_ip}] 音频总大小: {len(audio_data)} 字节 ({len(audio_data)/2/SAMPLE_RATE:.2f}秒)")

                            # 保存录音文件
                            current_timestamp = datetime.now()
                            saved_file = await self.save_audio([audio_data], current_timestamp)
                            if saved_file:
                                print(f"✅ [{client_ip}] 音频已保存: {saved_file}")

                            # 处理语音识别 + AI对话 + 语音合成
                            if self.use_model:
                                try:
                                    # 步骤1: 语音识别（ASR）
                                    recognized_text = await self.recognize_audio(audio_data)
                                    
                                    if not recognized_text:
                                        print(f"⚠️ [{client_ip}] 未识别到文字，跳过处理")
                                        await websocket.ping()  # 发送结束信号
                                        continue

                                    # 步骤2: 调用百炼应用（支持多轮对话）
                                    response_data = await self.call_bailian_app(
                                        prompt=recognized_text,
                                        session_id=client_state["session_id"]
                                    )
                                    
                                    response_text = response_data["text"]
                                    client_state["session_id"] = response_data["session_id"]  # 更新会话ID

                                    # 步骤3: 语音合成（TTS）
                                    tts_audio = await self.synthesize_speech(response_text)
                                    
                                    if tts_audio:
                                        # 步骤4: 流式发送音频给ESP32
                                        await self.stream_audio_to_esp32(
                                            websocket, 
                                            tts_audio,
                                            client_state["audio_tracker"]
                                        )
                                    
                                    # 发送ping作为结束标志
                                    await websocket.ping()

                                except Exception as e:
                                    print(f"❌ [{client_ip}] 处理失败: {e}")
                            else:
                                print(f"⚠️ [{client_ip}] 未启用AI模型")
                                await websocket.ping()

                    elif event == "recording_cancelled":
                        print(f"⚠️ [{client_ip}] 录音取消")
                        client_state["is_recording"] = False
                        client_state["audio_buffer"] = bytearray()

                except json.JSONDecodeError as e:
                    print(f"❌ [{client_ip}] JSON解析错误: {e}")
                except Exception as e:
                    print(f"❌ [{client_ip}] 处理消息错误: {e}")

        except websockets.exceptions.ConnectionClosed:
            print(f"🔌 [{client_ip}] 客户端断开连接")
        except Exception as e:
            print(f"❌ [{client_ip}] 连接错误: {e}")

    async def stream_audio_to_esp32(self, websocket, audio_data: bytes, audio_tracker: dict):
        """
        🌊 流式发送音频给ESP32
        
        参数:
            websocket: WebSocket连接
            audio_data: 完整音频数据
            audio_tracker: 音频发送跟踪器
        """
        try:
            # 分块发送（每块3200字节 ≈ 200ms）
            chunk_size = 3200
            total_chunks = (len(audio_data) + chunk_size - 1) // chunk_size
            
            print(f"🌊 开始流式发送音频: 总大小 {len(audio_data)} 字节, 分 {total_chunks} 块")
            
            for i in range(0, len(audio_data), chunk_size):
                chunk = audio_data[i:i+chunk_size]
                
                # 发送音频块
                await websocket.send(chunk)
                
                # 更新跟踪信息
                audio_tracker["total_sent"] += len(chunk)
                audio_tracker["last_time"] = time.time()
                
                print(f"   → 发送音频块 {i//chunk_size + 1}/{total_chunks}: {len(chunk)} 字节")
                
                # 短暂延迟，避免发送过快
                await asyncio.sleep(0.01)
            
            print(f"✅ 音频发送完成，总计: {audio_tracker['total_sent']} 字节")
            
        except Exception as e:
            print(f"❌ 发送音频失败: {e}")

    async def save_audio(self, audio_buffer, timestamp):
        """保存音频数据为MP3文件"""
        if not audio_buffer:
            return None

        try:
            audio_data = b"".join(audio_buffer)
            
            timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S")
            wav_filename = os.path.join(self.output_dir, f"recording_{timestamp_str}.wav")
            mp3_filename = os.path.join(self.output_dir, f"recording_{timestamp_str}.mp3")

            # 保存为WAV文件
            with wave.open(wav_filename, "wb") as wav_file:
                wav_file.setnchannels(CHANNELS)
                wav_file.setsampwidth(BIT_DEPTH // 8)
                wav_file.setframerate(SAMPLE_RATE)
                wav_file.writeframes(audio_data)

            # 转换为MP3
            audio = AudioSegment.from_wav(wav_filename)
            audio.export(mp3_filename, format="mp3", bitrate="128k")
            os.remove(wav_filename)

            duration = len(audio_data) / BYTES_PER_SAMPLE / SAMPLE_RATE
            print(f"✅ 音频保存成功:")
            print(f"   时长: {duration:.2f} 秒")
            print(f"   大小: {len(audio_data) / 1024:.1f} KB")

            return mp3_filename

        except Exception as e:
            print(f"❌ 保存音频失败: {e}")
            return None

    def get_local_ips(self):
        """获取本机所有可用的IP地址"""
        ips = []
        try:
            hostname = socket.gethostname()
            for info in socket.getaddrinfo(hostname, None):
                if info[0] == socket.AF_INET:
                    ip = info[4][0]
                    if ip not in ips and not ip.startswith("127."):
                        ips.append(ip)

            if not ips:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                try:
                    s.connect(("8.8.8.8", 80))
                    ip = s.getsockname()[0]
                    if ip not in ips and not ip.startswith("127."):
                        ips.append(ip)
                except:
                    pass
                finally:
                    s.close()

            ips.append("127.0.0.1")

        except Exception as e:
            print(f"⚠️  获取本机IP地址失败: {e}")
            ips = ["127.0.0.1"]

        return ips

    async def start_server(self):
        """启动WebSocket服务器"""
        print("=" * 60)
        print("ESP32音频WebSocket服务器 - 百炼应用版")
        print("=" * 60)

        local_ips = self.get_local_ips()
        print("可用的连接地址:")
        for ip in local_ips:
            print(f"  - ws://{ip}:{WS_PORT}")

        if self.use_model:
            print(f"\n响应模式: 百炼应用 + 语音识别 + 语音合成")
            print(f"应用ID: {self.app_id}")
            print(f"ASR模型: {ASR_MODEL}")
            print(f"TTS模型: {TTS_MODEL} (音色: {TTS_VOICE})")
        else:
            print(f"\n响应模式: 未启用")
        print("=" * 60)
        print("\n等待ESP32连接...\n")

        async with websockets.serve(self.handle_client, WS_HOST, WS_PORT):
            await asyncio.Future()


def main():
    """程序入口点"""
    server = WebSocketAudioServer()

    try:
        asyncio.run(server.start_server())
    except KeyboardInterrupt:
        print("\n\n⚠️  服务器已停止")


if __name__ == "__main__":
    main()
