
import torch
import torch.nn as nn


class AbuyaNexusL(nn.Module):
    def __init__(
        self,
        vocab_size=256,
        embed_dim=128,
        num_heads=4,
        num_layers=2,
        max_length=256
    ):
        super().__init__()

        self.token_embedding = nn.Embedding(vocab_size, embed_dim)
        self.position_embedding = nn.Embedding(max_length, embed_dim)

        layer = nn.TransformerEncoderLayer(
            d_model=embed_dim,
            nhead=num_heads,
            batch_first=True
        )

        self.transformer = nn.TransformerEncoder(
            layer,
            num_layers=num_layers
        )

        self.output_layer = nn.Linear(embed_dim, vocab_size)
        self.max_length = max_length

    def forward(self, tokens):
        batch_size, sequence_length = tokens.shape

        positions = torch.arange(
            sequence_length,
            device=tokens.device
        ).unsqueeze(0).expand(batch_size, -1)

        x = (
            self.token_embedding(tokens)
            + self.position_embedding(positions)
        )

        mask = torch.triu(
            torch.ones(
                sequence_length,
                sequence_length,
                device=tokens.device
            ),
            diagonal=1
        ).bool()

        x = self.transformer(x, mask=mask)
        return self.output_layer(x)
