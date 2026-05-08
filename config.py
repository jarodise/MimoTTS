"""Configuration constants for MiMo TTS GUI."""

API_BASE_URL = "https://api.xiaomimimo.com/v1"

MODELS = {
    "preset": "mimo-v2.5-tts",
    "design": "mimo-v2.5-tts-voicedesign",
    "clone": "mimo-v2.5-tts-voiceclone"
}

PRESET_VOICES = {
    "中文女声": [
        {"name": "冰糖", "id": "冰糖", "description": "清澈甜美的年轻女声"},
        {"name": "茉莉", "id": "茉莉", "description": "温柔知性的成熟女声"}
    ],
    "中文男声": [
        {"name": "苏打", "id": "苏打", "description": "阳光活力的年轻男声"},
        {"name": "白桦", "id": "白桦", "description": "沉稳磁性的成熟男声"}
    ],
    "英文女声": [
        {"name": "Mia", "id": "Mia", "description": "Bright, youthful female voice"},
        {"name": "Chloe", "id": "Chloe", "description": "Warm, sophisticated female voice"}
    ],
    "英文男声": [
        {"name": "Milo", "id": "Milo", "description": "Energetic, friendly male voice"},
        {"name": "Dean", "id": "Dean", "description": "Deep, authoritative male voice"}
    ]
}

STYLE_TAGS = {
    "基础情绪": ["开心", "悲伤", "愤怒", "恐惧", "惊讶", "兴奋", "委屈", "平静", "冷漠"],
    "复合情绪": ["怅然", "欣慰", "无奈", "愧疚", "释然", "嫉妒", "厌倦", "忐忑", "动情"],
    "整体语调": ["温柔", "高冷", "活泼", "严肃", "慵懒", "俏皮", "深沉", "干练", "凌厉"],
    "音色定位": ["磁性", "醇厚", "清亮", "空灵", "稚嫩", "苍老", "甜美", "沙哑", "醇雅"],
    "人设腔调": ["夹子音", "御姐音", "正太音", "大叔音", "台湾腔"],
    "方言": ["东北话", "四川话", "河南话", "粤语"],
    "唱歌": ["唱歌"]
}

MAX_CLONE_FILE_SIZE_MB = 10
SUPPORTED_CLONE_FORMATS = [".mp3", ".wav"]

OUTPUT_SAMPLE_RATE = 24000
AUDIO_FORMATS = ["wav", "pcm16"]
