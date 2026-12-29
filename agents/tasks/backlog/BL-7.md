- [ ] **BL-7:** Two message wordings (Smith S34-C.3 minor). (a) Drop the odd colon in "version: is required but missing". (b) An empty file gives four "column missing" lines; give one "file is empty" line. **L1**.
  (*Owner: Neo | Level: L1 | Trace: Smith S34-C.3 minor wording | Verification: `bobp make test-q ARGS="-k check"` passes with tests pinning both messages; `bobp make lint` clean*)
