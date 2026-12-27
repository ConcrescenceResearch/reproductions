# Concrescence TypeScript client

No dependencies. `npm install concrescence`, on Node 18 or later. From the source, `npm run build` here, or import `src/index.ts` directly with Node 22.18 or later.

```ts
import { Client } from "concrescence";
const atlas = new Client();
const { rows, citation } = await atlas.kevListingLagRows({ filters: { "days.gt": 365 }, sort: "-days", limit: 5 });
const triage = await atlas.cveTriage(["CVE-2021-44228"]);
```

`src/index.ts` is generated: edit `core.ts`, then run `node sdk/codegen/build.mjs`.

## Links

- [Developer documentation](https://concrescence.si/developers/) and [API plans](https://concrescence.si/developers/#dev-plans) (no key is needed to read)
- [Integrations](https://concrescence.si/integrations/) for AI assistants and editors
- [Public-records dataset](https://huggingface.co/datasets/ConcrescenceResearch/concrescence-public-records)
- [Research](https://concrescence.si/research/) and [products](https://concrescence.si/products/)
- [Support](https://concrescence.si/contact/)

## Licence

The MIT licence in `LICENSE` covers this client code only. It does not cover the data the API returns, the Concrescence site or paid products; each record keeps its source's licence.
