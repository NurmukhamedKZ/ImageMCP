import asyncio
import base64
import time
import uuid
from io import BytesIO
import torch

from mcp.server.fastmcp import FastMCP

from .config import settings
from .pipeline import generate


mcp = FastMCP(
    "local-image-gen",
    host=settings.host,
    port=settings.port,
    log_level="INFO",
)


@mcp.tool()
async def generate_image(
    prompt: str,
    width: int = 1024,
    height: int = 1024,
    num_inference_steps: int = 4,
    guidance_scale: float = 1.0,
    seed: int | None = None,
    save_to_disk: bool = True,
) -> dict:
    """Generate an image with the local FLUX model on the GPU box.

    Args:
        prompt: What to draw.
        width: Pixel width, multiple of 8. Instagram square: 1024 or 1088.
        height: Pixel height, multiple of 8. Instagram portrait: 1024 or 1088.
        num_inference_steps: Denoising steps. Lower = faster. 4 for distilled klein.
        guidance_scale: Prompt adherence. 1.0 for distilled models, ~3.5 for non-distilled.
        seed: Reproducible seed. Use the same seed across carousel slides for style consistency.
        save_to_disk: Save PNG to IMG_OUTPUT_DIR and return the path.

    Returns:
        Dict with image_b64 (PNG), path (if saved), seed_used, elapsed_seconds.
        On error: {"error": str, "error_type": str}.
    """
    used_seed = seed if seed is not None else int(time.time() * 1000) % (2**31)

    try:
        start = time.time()
        image = await asyncio.to_thread(
            generate,
            prompt=prompt,
            width=width,
            height=height,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            seed=used_seed,
        )
        elapsed = round(time.time() - start, 2)
    except torch.cuda.OutOfMemoryError:
        return {
            "error": "CUDA out of memory. Try a smaller image (e.g. 768x768) or close other GPU apps.",
            "error_type": "OOM",
        }
    except Exception as e:
        return {"error": str(e), "error_type": type(e).__name__}

    buf = BytesIO()
    image.save(buf, format="PNG", optimize=True)
    image_b64 = base64.b64encode(buf.getvalue()).decode()

    result: dict = {
        "image_b64": image_b64,
        "seed_used": used_seed,
        "width": width,
        "height": height,
        "elapsed_seconds": elapsed,
    }

    if save_to_disk:
        out_path = settings.output_dir / f"{used_seed}_{uuid.uuid4().hex[:6]}.png"
        image.save(out_path, format="PNG", optimize=True)
        result["path"] = str(out_path.resolve())

    return result


if __name__ == "__main__":
    import torch as _torch
    mcp.run(transport="streamable-http")
