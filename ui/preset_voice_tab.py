"""Preset voice synthesis tab."""
import os
import tempfile
import gradio as gr
from utils.history import HistoryManager
from utils.validators import validate_text
from ui.components import (
    create_style_control_section,
    create_audio_output_section,
    get_voice_choices,
    get_voice_description,
    build_style_content,
    update_tag_selection,
    toggle_style_visibility
)


def create_preset_voice_tab(get_client, history: HistoryManager, api_key_input):
    """Create the preset voice synthesis tab."""
    with gr.Tab("预置音色"):
        gr.Markdown("## 使用预置精品音色进行语音合成")

        with gr.Row():
            with gr.Column(scale=1):
                voice_dropdown = gr.Dropdown(
                    choices=get_voice_choices(),
                    label="选择音色",
                    value="冰糖",
                    interactive=True
                )
                voice_info = gr.Markdown(get_voice_description("冰糖"))

                singing_mode = gr.Checkbox(label="唱歌模式", value=False)

            with gr.Column(scale=2):
                text_input = gr.Textbox(
                    label="合成文本",
                    placeholder="请输入要合成的文本...",
                    lines=5
                )

                gr.Examples(
                    examples=[
                        "今天天气真好，阳光明媚，让人心情愉悦。",
                        "恭喜你获得了第一名！真是太棒了！",
                        "晚上好，欢迎收听今天的节目。",
                        "春眠不觉晓，处处闻啼鸟。夜来风雨声，花落知多少。"
                    ],
                    inputs=text_input,
                    label="示例文本"
                )

        # Style control
        style_controls = create_style_control_section()

        with gr.Row():
            synthesize_btn = gr.Button("开始合成", variant="primary", scale=3)
            clear_btn = gr.Button("清空", scale=1)

        audio_output, status_text = create_audio_output_section()

        save_btn = gr.Button("保存到历史")

        # Event handlers
        voice_dropdown.change(
            fn=get_voice_description,
            inputs=[voice_dropdown],
            outputs=[voice_info]
        )

        style_controls["style_mode"].change(
            fn=toggle_style_visibility,
            inputs=[style_controls["style_mode"]],
            outputs=[
                style_controls["natural_group"],
                style_controls["tag_group"],
                style_controls["director_group"]
            ]
        )

        style_controls["tag_category"].change(
            fn=update_tag_selection,
            inputs=[style_controls["tag_category"]],
            outputs=[style_controls["tag_selection"]]
        )

        def on_synthesize(api_key, text, voice, singing, style_mode, natural_instruction,
                          tag_category, tag_selection, custom_tag,
                          role_desc, scene_desc, direction_desc):
            if not api_key:
                gr.Warning("请先设置 API Key")
                return None, "**错误**: 请先设置 API Key"

            is_valid, error = validate_text(text)
            if not is_valid:
                gr.Warning(error)
                return None, f"**错误**: {error}"

            # Build style content
            style_instruction, audio_tag = build_style_content(
                style_mode, natural_instruction, tag_category, tag_selection,
                custom_tag, role_desc, scene_desc, direction_desc
            )

            # Handle singing mode
            if singing:
                audio_tag = "(唱歌)"

            try:
                client = get_client(api_key)
                audio_bytes = client.synthesize_with_preset(
                    text=text,
                    voice=voice,
                    style_instruction=style_instruction,
                    audio_tag=audio_tag
                )

                # Save to temp file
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
            inputs=[
                api_key_input, text_input, voice_dropdown, singing_mode,
                style_controls["style_mode"],
                style_controls["natural_instruction"],
                style_controls["tag_category"],
                style_controls["tag_selection"],
                style_controls["custom_tag"],
                style_controls["role_desc"],
                style_controls["scene_desc"],
                style_controls["direction_desc"]
            ],
            outputs=[audio_output, status_text]
        )

        def on_save(text, voice, style_mode, audio_output):
            if audio_output is None:
                gr.Warning("请先合成音频")
                return
            history.save_preset(text, voice, style_mode or "", audio_output)
            gr.Info("已保存到历史记录")

        save_btn.click(
            fn=on_save,
            inputs=[text_input, voice_dropdown, style_controls["style_mode"], audio_output],
            outputs=[]
        )

        def on_clear():
            return "", "冰糖", False, None, ""

        clear_btn.click(
            fn=on_clear,
            outputs=[text_input, voice_dropdown, singing_mode, audio_output, status_text]
        )
