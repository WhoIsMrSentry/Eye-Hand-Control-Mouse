"""Public API for src.hand package."""
try:
	from .AiVirtualMouseProject import start
except Exception:
	# fallback: try top-level import
	from AiVirtualMouseProject import start

__all__ = ["start"]
