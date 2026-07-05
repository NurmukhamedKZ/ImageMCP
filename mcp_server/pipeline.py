import sys

import torch
from PIL import Image
from diffusers import FluxPipeline

from .config import settings


_pipeline: FluxPipeline | None = None
_load_lock_count: int = 0


def get_pipeline() -> FluxPipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = _load_pipeline()
    return _pipeline


def _load_pipeline() -> FluxPipeline:
    print(f"[pipeline] loading {settings.model_id} on {settings.device}", file=sys.stderr, flush=True)
    pipe = FluxPipeline.from_pretrained(
        settings.model_id,
        torch_dtype=torch.bfloat16,
        cache_dir=settings.cache_dir,
    )

    if settings.device == "cuda" and torch.cuda.is_available():
        pipe.enable_model_cpu_offload()
        if settings.low_vram:
            pipe.vae.enable_tiling()
            pipe.vae.enable_slicing()
            pipe.enable_attention_slicing(1)
    else:
        pipe.to(settings.device)

    print("[pipeline] ready", file=sys.stderr, flush=True)
    return pipe


def generate(
    prompt: str,
    width: int,
    height: int,
    num_inference_steps: int,
    guidance_scale: float,
    seed: int,
) -> Image.Image:
    pipe = get_pipeline()
    generator = torch.Generator(device="cpu").manual_seed(seed)

    result = pipe(
        prompt=prompt,
        width=width,
        height=height,
        num_inference_steps=num_inference_steps,
        guidance_scale=guidance_scale,
        generator=generator,
    )
    return result.images[0]
