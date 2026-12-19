"""Abuya Nexus X V0.2: text-conditioned temporal generator research model.

This is an untrained architecture prototype, not a production video generator.
"""
import torch
from torch import nn
import torch.nn.functional as F


class ConditionedVideoBlock(nn.Module):
    """3D residual block modulated by the encoded text prompt."""

    def __init__(self, channels, condition_width):
        super().__init__()
        self.norm = nn.GroupNorm(8, channels)
        self.conv = nn.Conv3d(channels, channels, 3, padding=1)
        self.modulation = nn.Linear(condition_width, channels * 2)
        self.activation = nn.GELU()

    def forward(self, x, condition):
        scale, shift = self.modulation(condition).chunk(2, dim=1)
        scale = scale[:, :, None, None, None]
        shift = shift[:, :, None, None, None]
        hidden = self.norm(x)
        hidden = hidden * (1.0 + scale) + shift
        hidden = self.activation(self.conv(self.activation(hidden)))
        return x + hidden * 0.2


class AbuyaNexusXv02(nn.Module):
    """Generate [batch, frames, RGB, height, width] from byte-token IDs."""

    def __init__(
        self, vocab_size=257, text_width=64, channels=64,
        frames=8, height=32, width=32,
    ):
        super().__init__()
        if channels < 8 or channels % 8:
            raise ValueError("channels must be at least 8 and divisible by 8.")
        if frames < 2 or height < 8 or width < 8:
            raise ValueError("Use at least 2 frames and spatial dimensions of 8 or more.")
        self.frames, self.height, self.width = frames, height, width
        self.token_embedding = nn.Embedding(vocab_size, text_width, padding_idx=0)
        self.text_encoder = nn.Sequential(
            nn.Linear(text_width, channels), nn.GELU(),
            nn.Linear(channels, channels), nn.LayerNorm(channels),
        )
        self.seed = nn.Parameter(torch.randn(1, channels, 2, 4, 4) * 0.02)
        self.temporal_embedding = nn.Parameter(torch.randn(1, channels, frames, 1, 1) * 0.01)
        self.input_projection = nn.Conv3d(channels, channels, 3, padding=1)
        self.blocks = nn.ModuleList([
            ConditionedVideoBlock(channels, channels),
            ConditionedVideoBlock(channels, channels),
        ])
        self.output_norm = nn.GroupNorm(8, channels)
        self.to_rgb = nn.Conv3d(channels, 3, 3, padding=1)

    def encode_text(self, token_ids):
        if token_ids.ndim != 2:
            raise ValueError("token_ids must have shape [batch, sequence].")
        embedded = self.token_embedding(token_ids)
        mask = (token_ids != 0).unsqueeze(-1)
        pooled = (embedded * mask).sum(1) / mask.sum(1).clamp_min(1)
        return self.text_encoder(pooled)

    def forward(self, token_ids):
        condition = self.encode_text(token_ids)
        batch = token_ids.shape[0]
        x = self.seed.expand(batch, -1, -1, -1, -1)
        x = F.interpolate(
            x, size=(self.frames, self.height, self.width),
            mode="trilinear", align_corners=False,
        )
        x = x + self.temporal_embedding
        x = self.input_projection(x)
        for block in self.blocks:
            x = block(x, condition)
        x = F.gelu(self.output_norm(x))
        video = torch.tanh(self.to_rgb(x))
        return video.permute(0, 2, 1, 3, 4).contiguous()
