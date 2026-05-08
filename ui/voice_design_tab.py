"""Voice design synthesis tab."""
import os
import tempfile
import random
import gradio as gr
from utils.history import HistoryManager
from utils.preset_manager import PresetManager
from utils.validators import validate_text
from ui.components import create_audio_output_section

VOICE_DESIGN_EXAMPLES = [
    "年轻女性，温柔甜美的声音，语速适中",
    "Deep, gravelly voice of an older gentleman, slow and deliberate",
    "活泼的少女，声音清亮，带着俏皮感",
    "Warm, confident male voice with a slight British accent",
    "低沉磁性的男声，像深夜电台DJ，语速缓慢",
    "Energetic young man, fast-paced and enthusiastic",
    "成熟女性，声音醇厚，带着知性气质",
    "Calm, soothing voice of a meditation guide",
    "苍老的老人，声音沧桑，带着北方口音",
    "Sweet, innocent child's voice, high-pitched and playful"
]


def create_voice_design_tab(get_client, history: HistoryManager, preset_manager: PresetManager, api_key_input):
    """Create the voice design synthesis tab."""
    with gr.Tab("音色设计"):
        gr.Markdown("## 使用文本描述设计自定义音色")

        gr.Markdown("""
        **写作指南**: 好的音色描述应包含以下维度（不需要面面俱到）:
        - **性别与年龄**: 如"年轻女性"、"五十多岁的中年男性"
        - **音色质感**: 如"磁性"、"沙哑"、"清亮"
        - **情绪语气**: 如"温柔"、"自信"、"慵懒"
        - **语速节奏**: 如"语速适中"、"缓慢沉稳"
        """)

        voice_description = gr.Textbox(
            label="音色描述（Voice Design Prompt）",
            placeholder="描述你想要的音色特征...",
            lines=4
        )

        gr.Examples(
            examples=VOICE_DESIGN_EXAMPLES,
            inputs=voice_description,
            label="示例音色描述"
        )

        random_btn = gr.Button("随机音色描述", size="sm")

        text_input = gr.Textbox(
            label="合成文本",
            placeholder="请输入要合成的文本...",
            lines=5
        )

        gr.Examples(
            examples=[
                "你好，欢迎来到我的世界。",
                "Hello, welcome to my world.",
                "春眠不觉晓，处处闻啼鸟。",
                "让我们一起开始今天的旅程吧。"
            ],
            inputs=text_input,
            label="示例文本"
        )

        with gr.Row():
            synthesize_btn = gr.Button("开始合成", variant="primary", scale=3)
            clear_btn = gr.Button("清空", scale=1)

        audio_output, status_text = create_audio_output_section()

        with gr.Row():
            save_history_btn = gr.Button("保存到历史")
            save_preset_btn = gr.Button("保存为音色预设", variant="secondary")

        with gr.Group(visible=False) as save_preset_group:
            preset_name_input = gr.Textbox(label="预设名称", placeholder="输入预设名称...")
            with gr.Row():
                confirm_save_btn = gr.Button("确认保存", variant="primary", size="sm")
                cancel_save_btn = gr.Button("取消", size="sm")

        # Event handlers
        def on_random():
            return random.choice(VOICE_DESIGN_EXAMPLES)

        random_btn.click(fn=on_random, outputs=[voice_description])

        def on_synthesize(api_key, text, voice_desc):
            if not api_key:
                gr.Warning("请先设置 API Key")
                return None, "**错误**: 请先设置 API Key"

            is_valid, error = validate_text(text)
            if not is_valid:
                gr.Warning(error)
                return None, f"**错误**: {error}"

            if not voice_desc or not voice_desc.strip():
                gr.Warning("请输入音色描述")
                return None, "**错误**: 请输入音色描述"

            try:
                client = get_client(api_key)
                audio_bytes = client.synthesize_with_design(
                    text=text,
                    voice_description=voice_desc
                )

                os.makedirs("tmp", exist_ok=True)
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False, dir="tmp") as f:
                    f.write(audio_bytes)
                    audio_path = f.name

                return audio_path, "**成功**: 合成完成"

            except ValueError as e:
                gr.Error(str(e))
                return None, f"**错误**: {str(e)}"

        synthesize_btn.click(
            fn=on_synthesize,
            inputs=[api_key_input, text_input, voice_description],
            outputs=[audio_output, status_text]
        )

        def on_save_history(text, voice_desc, audio_output):
            if audio_output is None:
                gr.Warning("请先合成音频")
                return
            history.save_voice_design(text, voice_desc, audio_output)
            gr.Info("已保存到历史记录")

        save_history_btn.click(
            fn=on_save_history,
            inputs=[text_input, voice_description, audio_output],
            outputs=[]
        )

        def on_show_save_preset(voice_desc):
            if not voice_desc or not voice_desc.strip():
                gr.Warning("请先输入音色描述")
                return gr.update(visible=False)
            return gr.update(visible=True)

        save_preset_btn.click(
            fn=on_show_save_preset,
            inputs=[voice_description],
            outputs=[save_preset_group]
        )

        def on_confirm_save_preset(name, voice_desc):
            if not name or not name.strip():
                gr.Warning("请输入预设名称")
                return gr.update(visible=False)
            preset_manager.save_voice_design(name.strip(), voice_desc)
            gr.Info(f"预设 '{name}' 已保存")
            return gr.update(visible=False)

        confirm_save_btn.click(
            fn=on_confirm_save_preset,
            inputs=[preset_name_input, voice_description],
            outputs=[save_preset_group]
        )

        cancel_save_btn.click(
            fn=lambda: gr.update(visible=False),
            outputs=[save_preset_group]
        )

        def on_clear():
            return "", "", None, ""

        clear_btn.click(
            fn=on_clear,
            outputs=[voice_description, text_input, audio_output, status_text]
        )
