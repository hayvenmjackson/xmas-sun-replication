"""Training-time causality of the two shared projectors."""
import unittest

import torch
from torch import nn

from src.normalization import StepBatchNorm


class TemporalBatchNormTest(unittest.TestCase):
    def test_visual_and_sliding_prediction_layouts(self):
        torch.manual_seed(3072)
        # Visual rows are (batch, frame). Predictions are (start, batch, offset).
        for contexts, steps in [(1, 8), (5, 3)]:
            with self.subTest(contexts=contexts, steps=steps):
                pooled = nn.BatchNorm1d(4)
                with torch.no_grad():
                    pooled.weight.uniform_(0.5, 1.5)
                    pooled.bias.normal_()
                norm = StepBatchNorm(pooled, 'global', 0.1, temporal_causal=True)
                x = torch.randn(contexts, 6, steps, 4, requires_grad=True)
                rows = x.reshape(-1, 4)
                norm.begin_step()
                norm.set_groups(torch.zeros(len(rows), dtype=torch.long), 1,
                                contexts * steps, contexts=contexts)
                y = norm(rows).reshape_as(x)

                var, mean = torch.var_mean(x, dim=1, unbiased=False, keepdim=True)
                expected = (x - mean) * torch.rsqrt(var + norm.eps)
                torch.testing.assert_close(y, expected * pooled.weight + pooled.bias)

                # The first prediction must be independent of all later contexts and offsets.
                grad = torch.autograd.grad(y[0, 0, 0].sum(), x)[0]
                self.assertGreater(grad[0, :, 0].count_nonzero().item(), 0)
                self.assertEqual(grad[:, :, 1:].count_nonzero().item(), 0)
                self.assertEqual(grad[1:].count_nonzero().item(), 0)

                norm.commit_step()
                pooled(rows.detach())
                torch.testing.assert_close(norm.state_dict(), pooled.state_dict())
                torch.testing.assert_close(norm.eval()(rows), pooled.eval()(rows))

    def test_one_window_uses_saved_statistics(self):
        source = nn.BatchNorm1d(4).eval()
        norm = StepBatchNorm(source, 'global', 0.1, temporal_causal=True)
        x = torch.randn(8, 4)
        norm.begin_step()
        norm.set_groups(torch.zeros(8, dtype=torch.long), 1, 8)
        torch.testing.assert_close(norm(x), source(x))
        norm.commit_step()
        torch.testing.assert_close(norm.state_dict(), source.state_dict())

    def test_default_pooled_batchnorm_matches_pytorch(self):
        torch.manual_seed(3072)
        pooled = nn.BatchNorm1d(4)
        with torch.no_grad():
            pooled.weight.uniform_(0.5, 1.5)
            pooled.bias.normal_()
        norm = StepBatchNorm(pooled, 'global', 0.1)
        self.assertFalse(norm.temporal_causal)
        rows = torch.randn(48, 4)
        norm.begin_step()
        norm.set_groups(torch.zeros(len(rows), dtype=torch.long), 1, 8, contexts=1)
        y = norm(rows)
        expected = pooled(rows)
        norm.commit_step()
        torch.testing.assert_close(y, expected)
        torch.testing.assert_close(norm.state_dict(), pooled.state_dict())
