"""Abuya Nexus X V0.1: a tiny text-conditioned video research prototype.

This model is intentionally small and untrained. It demonstrates an original
spatiotemporal neural-network architecture; it is not a usable video generator.
"""
import torch
from torch import nn
import torch.nn.functional as F


class AbuyaNexusX(nn.Module):
    """Generate a low-resolution clip tensor from UTF-8 byte-token IDs."""

    def __init__(
        self,
        vocab_size: int = 257,
        text_width: int = 64,
        channels: int = 64,
        frames: int = 8,
        height: int = 32,
        width: int = 32,
    ):
        super().__init__()
        if frames < 2 or height < 8 or width < 8:
            raise ValueError("Use at least 2 frames and spatial dimensions of 8 or more.")
        self.frames = frames
        self.height = height
        self.width = width
        self.token_embedding = nn.Embedding(vocab_size, text_width, padding_idx=0)
        self.text_projection = nn.Sequential(
            nn.Linear(text_width, channels),
            nn.GELU(),
            nn.Linear(channels, channels),
        )
        self.seed = nn.Parameter(torch.randn(1, channels, 2, 4, 4) * 0.02)
        self.block1 = nn.Sequential(
            nn.Conv3d(channels, channels, 3, padding=1),
            nn.GroupNorm(8, channels),
            nn.GELU(),
        )
        self.block2 = nn.Sequential(
            nn.Conv3d(channels, channels // 2, 3, padding=1),
            nn.GroupNorm(8, channels // 2),
            nn.GELU(),
        )
        self.to_rgb = nn.Conv3d(channels // 2, 3, 3, padding=1)

    def forward(self, token_ids: torch.Tensor) -> torch.Tensor:
        if token_ids.ndim != 2:
            raise ValueError("token_ids must have shape [batch, sequence].")
        embedded = self.token_embedding(token_ids)
        mask = (token_ids != 0).unsqueeze(-1)
        pooled = (embedded * mask).sum(dim=1) / mask.sum(dim=1).clamp_min(1)
        condition = self.text_projection(pooled)[:, :, None, None, None]

        batch = token_ids.shape[0]
        x = self.seed.expand(batch, -1, -1, -1, -1) + condition
        x = F.interpolate(
            x, size=(max(2, self.frames // 2), self.height // 2, self.width // 2),
            mode="trilinear", align_corners=False
        )
        x = self.block1(x)
        x = F.interpolate(
            x, size=(self.frames, self.height, self.width),
            mode="trilinear", align_corners=False
        )
        x = self.block2(x)
        video = torch.tanh(self.to_rgb(x))
        return video.permute(0, 2, 1, 3, 4).contiguous()
