"""Shared UI components for MiMo TTS GUI."""
import gradio as gr
from config import STYLE_TAGS, PRESET_VOICES


def create_style_control_section():
    """Create the style control accordion with 3 modes."""
    components = {}

    with gr.Accordion("风格控制（可选）", open=False):
        style_mode = gr.Radio(
            choices=[
                ("自然语言描述", "natural"),
                ("音频标签", "tag"),
                ("导演模式", "director")
            ],
            label="风格控制方式",
            value=None
        )
        components["style_mode"] = style_mode

        # Natural language mode
        with gr.Group(visible=False) as natural_group:
            natural_instruction = gr.Textbox(
                label="风格描述",
                placeholder="例：用轻快上扬的语调，语速稍快，带着激动与小骄傲",
                lines=3
            )
            gr.Examples(
                examples=[
                    "用温柔舒缓的语调，像在讲睡前故事",
                    "用激昂有力的声音，像体育解说员一样充满激情",
                    "用慵懒随意的语气，像刚睡醒一样"
                ],
                inputs=natural_instruction,
                label="示例"
            )
            components["natural_group"] = natural_group
            components["natural_instruction"] = natural_instruction

        # Audio tag mode
        with gr.Group(visible=False) as tag_group:
            tag_category = gr.Dropdown(
                choices=list(STYLE_TAGS.keys()),
                label="标签类别",
                interactive=True
            )
            tag_selection = gr.CheckboxGroup(
                label="选择标签（可多选）",
                interactive=True
            )
            custom_tag = gr.Textbox(
                label="自定义标签",
                placeholder="输入自定义标签，如：深呼吸"
            )
            components["tag_group"] = tag_group
            components["tag_category"] = tag_category
            components["tag_selection"] = tag_selection
            components["custom_tag"] = custom_tag

        # Director mode
        with gr.Group(visible=False) as director_group:
            role_desc = gr.Textbox(
                label="【角色】",
                placeholder="人物身份、性格、外形气质、说话习惯",
                lines=2
            )
            scene_desc = gr.Textbox(
                label="【场景】",
                placeholder="发生了什么、和谁说话、情绪状态",
                lines=2
            )
            direction_desc = gr.Textbox(
                label="【指导】",
                placeholder="语速、气息、停顿、重音、音色质感、情绪起伏",
                lines=3
            )
            components["director_group"] = director_group
            components["role_desc"] = role_desc
            components["scene_desc"] = scene_desc
            components["direction_desc"] = direction_desc

    return components


def create_audio_output_section():
    """Create audio output with playback and download."""
    audio_output = gr.Audio(
        label="合成结果",
        type="filepath",
        interactive=False
    )
    status_text = gr.Markdown("")
    return audio_output, status_text


def get_voice_choices():
    """Get voice choices for dropdown."""
    choices = []
    for category, voices in PRESET_VOICES.items():
        for voice in voices:
            choices.append((f"{voice['name']} - {voice['description']}", voice["id"]))
    return choices


def get_voice_description(voice_id: str) -> str:
    """Get description for a voice ID."""
    for category, voices in PRESET_VOICES.items():
        for voice in voices:
            if voice["id"] == voice_id:
                return f"**{voice['name']}** ({category})\n\n{voice['description']}"
    return ""


def build_style_content(style_mode, natural_instruction, tag_category, tag_selection, custom_tag,
                        role_desc, scene_desc, direction_desc):
    """Build style content based on selected mode."""
    if style_mode == "natural":
        return natural_instruction, ""
    elif style_mode == "tag":
        tags = list(tag_selection) if tag_selection else []
        if custom_tag:
            tags.append(custom_tag)
        tag_str = "、".join(tags) if tags else ""
        return "", f"({tag_str})" if tag_str else ""
    elif style_mode == "director":
        parts = []
        if role_desc:
            parts.append(f"角色：{role_desc}")
        if scene_desc:
            parts.append(f"场景：{scene_desc}")
        if direction_desc:
            parts.append(f"指导：{direction_desc}")
        return "\n\n".join(parts), ""
    return "", ""


def update_tag_selection(category):
    """Update tag selection based on category."""
    if category and category in STYLE_TAGS:
        return gr.update(choices=STYLE_TAGS[category], value=[])
    return gr.update(choices=[], value=[])


def toggle_style_visibility(mode):
    """Toggle visibility of style control groups."""
    return (
        gr.update(visible=mode == "natural"),
        gr.update(visible=mode == "tag"),
        gr.update(visible=mode == "director")
    )
