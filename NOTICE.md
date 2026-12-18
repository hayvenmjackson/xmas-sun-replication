# Third-party notice

This is an independent replication. It is not endorsed by the SADL, LeWM or INTACT authors.

The repository contains or links to the following third-party work. Their original terms continue to apply.

- **SADL** (Sun et al., 2026; arXiv:2611.21596). Source: <https://github.com/zju3dv/SADL>. MIT License, Copyright (c) 2026 Junhan Sun, Hao Zhao and Guofeng Zhang. `sadl-official/LICENSE` is included. Four-task data are from the SADL Hugging Face release, <https://huggingface.co/DavidSunok/SADL>, and are not redistributed here.
- **LeWM / LeWorldModel** (Maes et al., 2026; arXiv:2603.19312). Source: <https://github.com/lucas-maes/le-wm>. The SADL release derives parts of its model code from LeWM under the MIT License; see `sadl-official/NOTICE.md` and `sadl-official/third_party/`.
- **INTACT** (Sun et al., 2026; arXiv:2607.26056). Historical INTACT E1 seed 42 weights in `stage-2b-intact-lewm/hf_pretrained/` are copies of the public upstream checkpoint used for the matched-continuation pilot. Check the upstream repository and checkpoint card for their terms.
- **TI-JEPA**. Source included under `stage-2-trained/ti-jepa/`. MIT License, Copyright (c) 2026 OliverZ-dot; see `stage-2-trained/ti-jepa/LICENSE`. The CartPole checkpoint is from the public TI-JEPA release.
- **LeJEPA** (Balestriero & LeCun, 2025; arXiv:2511.08544). The SIGReg idea is used through the SADL release and the LeWM code. No LeJEPA code is vendored here beyond what the upstream releases include.
- **stable-worldmodel**. Used by the SADL evaluation code and data loaders under its upstream license.

The paper is an independent draft by Hayven Jackson, not a publication of the SADL authors or their institutions. The four-task weights from this replication will be added in a later public release; see MODELS.md. The 243 GiB of four-task data and the `last.ckpt` training state remain on the network volume and are not part of this repository.

All third-party names and marks belong to their respective owners.
