# Patch342 private owner test

Built from the accepted dcee02f198efdc474420883df5f983af7f297b71 laboratory checkpoint. The standalone Patch213 rebuild script linked the production script object separately. Both battle objects and the lab ROM matched the accepted bytes. Production lacks the SGLab scenario and party injection symbols. The inherited unused variable and linker RWX warnings remain.

Use the private recovery instructions in RECOVERY.md and place tools/check_owner342.py as play/check.py. The boot check uses the controlled native harness and a disposable142 copy. It stops after Continue without navigation. Two local cold boots and one downloaded recovery boot gave identical logs at frame 1386, counter 142, six party members, map 24,53 and coordinates 30,47. The downloadable ROM matched the recovered build. All 52 recovery manifest entries passed.

This is a test candidate. No production battle, full playthrough, save write or reload was tested. Keep the accepted laboratory checkpoint and earlier fallbacks. No change to AI policy, original ROM or save.

- Production SHA256 0c9b0f4b32a1b698a9c8f68ca928093b5a88071c75028425e6cf0152dfb702b3
- Owner ZIP d21d9fd91686f530aeb19076b7105056151b0526a6c82acc19bcace6f95dc2ba
- Recovery fd2fe576e56eb797eeca069fa41e7aee7960a67cf6cba00eb1be08de89151c4b
- Manifest fcc1cde9512ed177111c55de18e90f5bbba137acbc50092fcdb5a06dabacaaff
