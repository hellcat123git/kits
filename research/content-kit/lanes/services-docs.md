# Lane: services-docs        Run: 2026-12-24   Calls used: about 19/~15 (over budget; about 6 page reads against a cap of 5, one failed)

Evidence grades: [fetch] = official page read now; [snippet] = official page text returned by search, page not opened; [3rd] = unofficial.
Exa hit its free rate limit mid-run; built-in WebSearch used afterwards (its answers are summaries of pages, graded snippet).

## Questions
- Q1 Style guides and Diataxis, licenses and key rules: answered
- Q2 Channel formats: mostly answered; LinkedIn "see more" fold UNVERIFIED; Buttondown/beehiiv length norms unknown
- Q3 Publishing MCP/APIs: answered in part (WordPress MCP adapter, official Notion MCP, LinkedIn/X draft support not confirmed)
- Q4 AI content stance and disclosure: answered for Google, YouTube, LinkedIn

## Queries run
- exa: "Google developer documentation style guide license", "Microsoft Writing Style Guide terms of use", "X help post character limit Premium", "LinkedIn help post character limit", "YouTube help video chapters timestamps", "YouTube help title description character limit", "Google Search Central AI-generated content guidance", "Search Central title links meta description", "YouTube disclosing altered synthetic content", "LinkedIn AI-generated content label", "Substack help post too long" -> useful
- websearch: LinkedIn fold; LinkedIn API drafts; Hashnode/Buffer/Substack APIs; Ghost/WordPress drafts; WordPress application passwords; X API pricing; Google helpful content; YouTube disclosure -> useful
- mcp-registry: ghost, wordpress, hashnode, buffer, notion, substack, linkedin, twitter, beehiiv, buttondown, typefully
- raw.githubusercontent: license files of MicrosoftDocs/microsoft-style-guide and evildmp/diataxis-documentation-framework

## Style guides and docs frameworks
| source | license | what a kit may do | evidence |
|---|---|---|---|
| Google developer documentation style guide | CC BY 4.0 (code samples Apache-2.0), "except as otherwise noted" | summarize, quote, adapt with attribution and link | SD1 [fetch] |
| Microsoft Writing Style Guide (MicrosoftDocs repo) | LICENSE is CC BY 4.0; LICENSE-CODE is MIT | same, with attribution; trademarks not licensed | SD2, SD3 [fetch/raw] |
| Diataxis | repo LICENSE.rst is CC BY-SA 4.0 | write our own summary and link; copied or adapted text would be share-alike | SD4 [raw] |

Cheat sheet, Google [SD1]: conversational and friendly; no pre-announcing; descriptive link text; second person; active voice; conditions before instructions; American spelling; sentence-case headings; numbered lists for sequences; serial comma; code in code font; UI elements bold; unambiguous dates; alt text. The guide says to depart from it when that improves content, and project style wins.
Cheat sheet, Microsoft top 10 [SD2]: bigger ideas, fewer words; write like you speak; use contractions; lead with what matters; be brief; sentence-style capitalization; no period at end of titles and headings; serial comma; one space after punctuation.
Diataxis use: classify each doc as tutorial, how-to, reference or explanation before drafting, one type per page (background knowledge of the framework, not re-fetched) [SD4].

## Channel formats
| channel | rule | evidence |
|---|---|---|
| X post | 280 characters free; up to 25,000 with any Premium tier; everyone can read long posts | SD5 [fetch] |
| X counting | weighted (CJK and emoji count 2) | SD6 [3rd, RedReplier 2026-09-09 citing docs.x.com] |
| X thread | each post has the same limit; X states no maximum thread length | SD7 [3rd] |
| X conflict | a third party reports X "How to Post" page says 4,000 for Premium while "About Premium" says 25,000 | SD8 [3rd, 2026-12-07] |
| LinkedIn post | 3,000 characters; drafts can be saved; automation/excess posting can reduce visibility | SD9 [snippet] |
| LinkedIn article | 125,000 characters (help page "updated 4 years ago") | SD10 [snippet] |
| LinkedIn fold | about 140 mobile / 210 desktop: UNVERIFIED, no official figure found; varies | SD11 [3rd] |
| YouTube title / description | 100 / 5,000 characters; first lines show before "more" | SD12, SD13 [snippet] |
| YouTube chapters | first timestamp 00:00; at least 3, ascending; each chapter at least 10 s; go in description | SD14 [snippet] |
| Substack email | Gmail clips above about 102KB; no word limit; over 1,000,000 characters cannot be saved (updated 2026-09-29) | SD15 [snippet] |
| beehiiv | subject defaults to post title, preview text to subtitle; A/B test on paid plans (2026-12-04) | SD16 [snippet] |
| Search title link | every page has a `<title>`; descriptive and concise; Google may use other sources (page 2025-12-10) | SD17 [snippet] |
| Meta description | no length limit; snippet truncated to device width; unique per page (2026-04-20) | SD18 [snippet] |

So: do not hardcode "60-character title" or "155-character description" as Google rules.

## Google on AI content and E-E-A-T; disclosure
- Quality is judged, not production method; automation used mainly to manipulate ranking is spam (2023-02-08) [SD19, snippet].
- Current gen-AI page (updated 2026-12-01): mass pages without added value may violate the scaled content abuse policy; manually fact-check and review all AI output, including titles, meta descriptions and alt text; consider telling readers how content was made [SD20, snippet].
- E-E-A-T: trust matters most; E-E-A-T is not itself a specific ranking factor [SD21, snippet].
- YouTube: disclosure required for realistic altered/synthetic content (real person saying or doing what they did not, altered real events, realistic invented scenes); AI help with outline, script, title, thumbnail does not require it; repeated non-disclosure can bring labels or penalties [SD22, snippet].
- LinkedIn: shows a C2PA icon on image/video carrying Content Credentials; no text-disclosure rule seen (not searched deeply) [SD23, snippet].

## Publishing (all optional)
| service | MCP (registry, seen 2026-12-24) | API / auth | drafts-only possible | evidence |
|---|---|---|---|---|
| Ghost | no clear Ghost CMS server surfaced | Admin API (key) | yes, create with status draft | SD24 |
| WordPress | ai.sprites/wordpress 1.1.0 (drafts you approve; hosted remote); com.easymcpai (242 tools) | REST + Application Passwords (WP 5.6+) | yes, status draft; password is not draft-scoped (inference) | SD25, SD30 |
| Buffer | official com.buffer/mcp, remote https://mcp.buffer.com/mcp | personal API key | yes, createPost saveToDraft: true | SD26, SD30 |
| Typefully | official com.typefully/mcp (can publish); io.usefulapi/typefully (drafts) | remote auth | MCP description says publish too; do not assume drafts-only | SD30 |
| Hashnode | io.github.mrfentmen/hashnode-mcp (queries) | GraphQL; Pro plan required for all API use since 2026-05-13 | UNVERIFIED | SD27 |
| Substack | io.github.conorbronsdon/substack-mcp 1.7.0 (long-form draft-only); dev.cotlet/substack (unofficial) | no official publishing API (3rd-party summary) | only via unofficial tools using account credentials | SD28, SD30 |
| LinkedIn | ai.com.mcp/linkedin (third party); app.theona planner | Posts API, w_member_social | no documented DRAFT on create (3rd-party) UNVERIFIED | SD29 |
| X | several third-party only (e.g. dev.1social/x-twitter) | pay-per-use: $0.015 per post create, $0.200 with a URL | no drafts endpoint checked (unknown) | SD31 |
| beehiiv / Buttondown | io.usefulapi/beehiiv 1.3.0 (draft posts, add subscribers); io.usefulapi/buttondown 1.16.0 (writes emails) | API key | beehiiv drafts yes; Buttondown UNVERIFIED | SD30 |
| Notion | several third-party (e.g. com.foreverworks/notion) | token/OAuth | n/a (not a publisher); official server not confirmed | SD30 |

## Findings
- Both major style guides allow a bundled cheat sheet with attribution; Diataxis is share-alike [SD1-SD4].
- Safest kit default: write Markdown files and let the user paste/publish; if anything, suggest Buffer (saveToDraft), Ghost or WordPress drafts. No MCP server by default (inference) [SD24-SD26].
- Channel limits change and official pages disagree (X), so the cheat sheet should carry a "checked on" date per number [SD5, SD8].

## Counter-evidence / problems found
- A draft flag is a request parameter, not a permission: the same credential can usually publish (inference).
- Third-party MCP servers asking for account credentials (Substack, LinkedIn, X) are a supply-chain and account-ban risk; code not inspected.
- MCP registry listing is not vetting; descriptions are the publishers' own claims.

## Gaps and suggested depth checks
- LinkedIn fold and API draft state; X drafts and counting page; official X thread help page.
- Open the YouTube, Search Central and LinkedIn pages directly to upgrade snippet grades.
- Buttondown/Substack subject and preview length norms; official Notion MCP; WordPress official MCP adapter.
- Disclosure rules on X, Substack, Medium, and legal duties (EU AI Act) left to the risks lane.

## Sources
- SD1 https://developers.google.com/style/highlights — docs — 2026-12-24 — fetch
- SD2 https://learn.microsoft.com/en-us/style-guide/top-10-tips-style-voice — docs — 2026-12-24 — fetch
- SD3 https://github.com/MicrosoftDocs/microsoft-style-guide/blob/main/LICENSE — repo — 2026-12-24 — api
- SD4 https://github.com/evildmp/diataxis-documentation-framework/blob/main/LICENSE.rst — repo — 2026-12-24 — api
- SD5 https://help.x.com/en/using-x/x-premium — docs — 2026-12-24 — fetch
- SD6 https://redreplier.com/blog/x-character-limit — blog — 2026-12-24 — search-snippet
- SD7 https://www.xvirals.com/guides/how-to-write-a-twitter-thread — blog — 2026-12-24 — search-snippet
- SD8 https://skedcast.com/resources/guides/x-premium-review — blog — 2026-12-24 — search-snippet
- SD9 https://www.linkedin.com/help/linkedin/answer/a528176 — docs — 2026-12-24 — search-snippet
- SD10 https://www.linkedin.com/help/linkedin/answer/a522483 — docs — 2026-12-24 — search-snippet
- SD11 https://contentin.io/blog/linkedin-post-character-limit/ — blog — 2026-12-24 — search-snippet
- SD12 https://support.google.com/youtube/answer/57404 — docs — 2026-12-24 — search-snippet
- SD13 https://support.google.com/youtube/answer/12948449 — docs — 2026-12-24 — search-snippet
- SD14 https://support.google.com/youtube/answer/9884579 — docs — 2026-12-24 — search-snippet
- SD15 https://support.substack.com/hc/en-us/articles/360038866571 — docs — 2026-12-24 — search-snippet
- SD16 https://www.beehiiv.com/support/article/30466984678679-options-on-the-email-page-of-the-post-flow — docs — 2026-12-24 — search-snippet
- SD17 https://developers.google.com/search/docs/appearance/title-link — docs — 2026-12-24 — search-snippet
- SD18 https://developers.google.com/search/docs/appearance/snippet — docs — 2026-12-24 — search-snippet
- SD19 https://developers.google.com/search/blog/2023/02/google-search-and-ai-content — docs — 2026-12-24 — search-snippet
- SD20 https://developers.google.com/search/docs/fundamentals/using-gen-ai-content — docs — 2026-12-24 — search-snippet
- SD21 https://developers.google.com/search/docs/fundamentals/creating-helpful-content — docs — 2026-12-24 — search-snippet
- SD22 https://support.google.com/youtube/answer/14328491 — docs — 2026-12-24 — search-snippet
- SD23 https://www.linkedin.com/help/linkedin/answer/a6282984 — docs — 2026-12-24 — search-snippet
- SD24 https://docs.ghost.org/admin-api/posts/creating-a-post — docs — 2026-12-24 — search-snippet
- SD25 https://developer.wordpress.org/rest-api/using-the-rest-api/application-passwords/ — docs — 2026-12-24 — search-snippet
- SD26 https://developers.buffer.com/examples/create-draft-post.html — docs — 2026-12-24 — search-snippet
- SD27 https://hashnode.com/changelog/2026-05-13-graphql-api-paid-access — docs — 2026-12-24 — search-snippet
- SD28 https://dev.to/equinoxaifinancergb/does-substack-have-an-api-2026-and-what-you-can-actually-get-29il — blog — 2026-12-24 — search-snippet
- SD29 https://adaptlypost.com/blog/linkedin-lifecyclestate-published-draft — blog — 2026-12-24 — search-snippet
- SD30 https://registry.modelcontextprotocol.io/v0/servers — registry — 2026-12-24 — api
- SD31 https://docs.x.com/x-api/getting-started/pricing — docs — 2026-12-24 — search-snippet
