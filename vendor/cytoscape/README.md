# Cytoscape.js

The site's graph page (`/graph/`, #572) draws the dependency graph with Cytoscape.js. The site serves this copy itself, not from a CDN.

- **Version:** 3.35.0, the file `dist/cytoscape.min.js` of the npm package `cytoscape`.
- **Source:** <https://registry.npmjs.org/cytoscape/-/cytoscape-3.35.0.tgz>. The tarball's npm integrity is `sha512-sMvBIXiGMnhkCaWz2R06FwF/27MNlS+Tqvi17foO9UhnUg3XGZccKjxsvEqQFAQYMSSZmN5SxYzUYlQ0DOJJ3g==`.
- **SHA-256 of `cytoscape.min.js`:** `71fa9ebec21a7ca2c40cff6aacc30d1f6464e363662ad4b2c197e1adc770cd94`. A test checks it.
- **Licence:** MIT, copyright The Cytoscape Consortium. The full text is in `LICENSE`, and the site serves it next to the library.

To update it, download the new tarball, check its integrity against npm's, copy the two files here, and change the version and both hashes above.
