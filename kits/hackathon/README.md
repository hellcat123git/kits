# Hackathon kit (external)

The hackathon kit lives in its own repo, [hellcat123git/hackathon-kit](https://github.com/hellcat123git/hackathon-kit),
because it has its own installer, hooks and tests. `kits/index.json` pins it to an exact commit; the monthly refresh moves
that pin forward only after review.

`scripts/kits install hackathon` checks out the pinned commit into `~/.cache/kits/external/` and tells the agent to follow
its `BOOTSTRAP.md`, which asks for the team size and roles, previews every change and installs into your hackathon repo only.
