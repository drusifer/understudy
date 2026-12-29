- [ ] **BL-5:** A missing `--with` file is reported as `stage.hosts` rather than `--with hosts` (Smith S34-C.3 D4). Report the name the owner typed. **L1**.
  (*Owner: Neo | Level: L1 | Trace: Smith S34-C.3 D4 | Verification: `bobp make test-q ARGS="-k with"` passes with a test pinning the message; `bobp make lint` clean*)
