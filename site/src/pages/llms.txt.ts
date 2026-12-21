import { llmsTxtRoute } from '@open-kitty/doc-toolkit/routes';

export const GET = llmsTxtRoute({
  title: 'spec-kitty-open-packs',
  // The doc-kitty-mcp line; matches links.mcp in api/index.json.ts.
  links: { mcp: true },
  description: 'Open Charter Packs for Spec Kitty (Brain Kitty): the pack catalog, artefact and contract reference, organisational support, and usage and authoring guides.',
  // Read relative to the site root (site/), the folder the build runs from.
  preamble: { file: 'src/llms-preamble.md' },
});
