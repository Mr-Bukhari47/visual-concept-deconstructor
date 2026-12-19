"""Application constants, dropdown options (with Auto-detect), and built-in sample data."""

from __future__ import annotations

AUTO_OPTION = "Auto-detect"

LANGUAGES = [
    AUTO_OPTION,
    "English",
    "Urdu",
    "Roman Urdu",
    "Arabic",
    "Hindi",
    "Spanish",
    "French",
    "German",
    "Chinese",
]

STUDY_LEVELS = [
    AUTO_OPTION,
    "School",
    "College",
    "University",
]

SUBJECTS = [
    AUTO_OPTION,
    "Biology",
    "Physics",
    "Chemistry",
    "Mathematics",
    "Computer Science",
    "History",
    "Economics",
    "Literature",
    "General / Other",
]

ANALOGY_STYLES = [
    AUTO_OPTION,
    "Everyday Life",
    "Cricket & Sports",
    "Kitchen & Cooking",
    "Factory & Systems",
    "Technology & Apps",
    "Nature",
]

MAX_IMAGE_BYTES = 200 * 1024 * 1024  # 200 MB
MAX_IMAGE_EDGE = 1600
MAX_PDF_BYTES = 200 * 1024 * 1024  # 200 MB
MAX_TEXT_CHARS = 12000
MIN_TEXT_CHARS = 15

ALLOWED_IMAGE_TYPES = ["jpg", "jpeg", "png", "webp", "heic", "heif"]

# Preferred free model family order on OpenRouter (Qwen prioritized as requested)
PREFERRED_TEXT_MODEL_KEYWORDS = [
    "qwen/qwen3",
    "qwen/qwen2.5",
    "qwen/",
    "google/gemini",
    "deepseek/",
    "meta-llama/",
    "mistralai/",
    "nvidia/",
]

PREFERRED_VISION_MODEL_KEYWORDS = [
    "qwen/qwen3-vl",
    "qwen/qwen2.5-vl",
    "qwen/",
    "google/gemini",
    "google/gemma",
    "meta-llama/llama-4",
    "meta-llama/llama-3.2",
    "mistralai/",
]

SAMPLE_PASSAGES = {
    "Biology: Photosynthesis": (
        "Photosynthesis is the process by which green plants, algae, and some bacteria convert light "
        "energy into chemical energy. It takes place inside chloroplasts containing the green pigment "
        "chlorophyll. During the light-dependent reactions in the thylakoid membranes, sunlight splits "
        "water molecules into oxygen, protons, and electrons, producing ATP and NADPH. In the light-independent "
        "reactions (Calvin cycle) in the stroma, ATP and NADPH power the fixation of carbon dioxide into "
        "glucose. Overall, light energy drives the transformation of water and carbon dioxide into glucose "
        "and oxygen, supplying energy for nearly all life on Earth."
    ),
    "CS: CPU Scheduling": (
        "CPU scheduling determines which ready process runs next on the processor. In First-Come, First-Served "
        "(FCFS), processes run in arrival order, which is simple but can cause the convoy effect when a long "
        "process blocks shorter ones. Shortest Job First (SJF) minimizes average waiting time but risks starving "
        "longer processes and requires estimating burst times. Round Robin assigns each process a fixed time "
        "quantum; if it does not finish, it is preempted and placed at the back of the ready queue, improving "
        "responsiveness for interactive systems. Too small a quantum increases context-switching overhead, while "
        "too large a quantum makes Round Robin behave like FCFS."
    ),
    "History: Causes of WWI": (
        "World War I erupted in 1914 from a combination of long-term tensions and an immediate trigger. "
        "Long-term causes are often remembered as MAIN: Militarism (an arms race among European powers), "
        "Alliances (rival blocs like the Triple Entente and Triple Alliance), Imperialism (competition for "
        "overseas colonies), and Nationalism (ethnic rivalries and national pride, especially in the Balkans). "
        "The immediate spark was the assassination of Archduke Franz Ferdinand of Austria-Hungary in Sarajevo "
        "in June 1914. Because of the interlocking alliance system, a regional conflict quickly escalated into "
        "a global war."
    ),
}
