"""Custom CSS styles for MiMo TTS GUI."""

CUSTOM_CSS = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto;
}

h1 {
    background: linear-gradient(135deg, #FF6B35 0%, #FF8C42 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    padding: 1rem 0;
}

.tab-nav button {
    font-size: 1rem !important;
    padding: 0.75rem 1.5rem !important;
}

.voice-card {
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    padding: 1rem;
    margin: 0.5rem 0;
    transition: all 0.3s ease;
}

.voice-card:hover {
    border-color: #FF6B35;
    box-shadow: 0 4px 12px rgba(255, 107, 53, 0.2);
}

.status-success {
    color: #4CAF50;
    font-weight: bold;
}

.status-error {
    color: #f44336;
    font-weight: bold;
}
"""
