# Patent texts

Plain-text versions of the 66 device patents used in the study. Each file is named after its publication number, so `CN110758645B.txt` in `claims/` holds the claims of the mooring patent discussed in Section 6 and the same name in `fulltext/` holds the whole document.

`claims/` starts at claim 1 and ends where the description begins. `fulltext/` keeps the bibliographic page (publication number, dates, assignee, classification), the abstract, the claims and the description, with the repeated page headers and page numbers taken out.

`index.csv` gives, for each patent, its publication number, the role it plays and the length of its claim text. Titles are left out because they are published in Chinese, and the first page of each file in `fulltext/` carries the original one:

| role | count | meaning |
| --- | --- | --- |
| `development` | 14 | patents read closely to define the seven fields and to build the slot schema |
| `case-mooring` | 1 | CN110758645B, the mooring mechanism reconstructed in Sections 6.2 to 6.8 |
| `case-vacuum` | 1 | CN116767425B, the vacuum mooring device quantified in Section 6.9 |
| `corpus` | 50 | screened and scored, used for the availability statistics of Section 5 |

The two case patents belong to the 16 used for development as well, so the `development` count is 14 and the total stays at 66.

The source is the published PDF of each patent from the Chinese national patent database. The PDFs were converted with `pdftotext -layout -enc UTF-8` and the output was cleaned of page furniture and of the extra spaces that the two-column layout leaves behind. No wording was altered. Where the conversion leaves a number and a unit apart, or a chemical formula flattened, the original PDF remains the authority.

Full texts are included rather than only the claims because two of the seven fields, the event condition and the unstated quantities, are usually stated in the description rather than in the claims, and a reader who wants to check a field that we left empty should be able to see the whole document.

These documents are published by the patent office and carry no restriction on reproduction. They are redistributed here for review and replication only, and the rights in the technical content remain with the applicants and inventors listed on each document.
