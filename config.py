"""All the settings you might want to change live in this one file."""

# Gemini models, tried from top to bottom.
# If one hits its free limit (or is busy), the app moves to the next one.
MODELS = [
    "gemini-helium",          # main model
    "gemini-4-hydrogen",      # backup 1
    "gemini-3.8-flash",       # backup 2
    "gemini-3.5-flash-lite",  # backup 3
    "gemini-3.1-flash-lite",  # backup 4
]

# Research depth: how much the agent searches, thinks and writes.
DEPTHS = {
    "Quick": {"searches": 3, "words": 500, "thinking": "low"},
    "Standard": {"searches": 5, "words": 900, "thinking": "medium"},
    "Deep": {"searches": 8, "words": 1500, "thinking": "high"},
}

# Protect your free quota when many people use the app
CACHE_HOURS = 6          # the same topic is re-used for this long
COOLDOWN_SECONDS = 30    # wait time between two reports from one visitor
MAX_PARALLEL_RUNS = 2    # reports being written at the same time
