# Schedule D — securities sales and supplied distribution subtotals

- Document: `sd` (form, tax year 2025)
- Note: Special-gain feeders are computed from 1099-DIV box 2b/2d. Section 1202 distributions, non-securities source forms are refused. Lines 6 and 14 come from the Capital Loss Carryover Worksheet (`clcw`), held as negative amounts. Boolean flow predicates are shown even when their printed line is skipped.

## (helper) — `sd.no`

- **Authored helper label:** Year parameter household.no (false)
- **Encoded (Bool):** Enter false (household.no).
- Expr: `{"op":"param","ref":"household.no"}`
- Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)

## (gate) — `sd.sold_other`

- **Authored helper label:** In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale.
- **Encoded (Bool):** Input — In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale.
- Expr: `{"op":"input","source":"In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale."}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File; p. 1, "To report a gain from Form 2439 or 6252 or Part I of Form 4797" and "To report a gain or loss from Form 4684, 6781, or 8824" (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.business_property`

- **Authored helper label:** Was any of that property used in a business or rented out, or was it oil, gas or mineral property? Count any sale of something that was not held as an investment or for personal use.
- **Encoded (Bool):** Input — Was any of that property used in a business or rented out, or was it oil, gas or mineral property? Count any sale of something that was not held as an investment or for personal use.
- Expr: `{"op":"input","source":"Was any of that property used in a business or rented out, or was it oil, gas or mineral property? Count any sale of something that was not held as an investment or for personal use."}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Use Form 4797 to report the following." and "Real property used in your trade or business" (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.business_property_if_sold`

- **Authored helper label:** Whether property sold or traded was business, rental or mineral property (Form 4797), asked only with a sale or trade of real estate or business property or a sale paid for over more than one year (false without one)
- **Encoded (Bool):** Choose — [helper "In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale." = true → helper "Was any of that property used in a business or rented out, or was it oil, gas or mineral property? Count any sale of something that was not held as an investment or for personal use."] [helper "In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale." = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["sd.sold_other",{"const":true}],"op":"test"},"then":"sd.business_property"},{"guard":{"eq":["sd.sold_other",{"const":false}],"op":"test"},"then":"sd.no"}],"op":"choose"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Use Form 4797 to report the following." and "Real property used in your trade or business" (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.installment`

- **Authored helper label:** Does any payment for any of it come in a year after the year of the sale, with the gain reported as the payments arrive (an installment sale)?
- **Encoded (Bool):** Input — Does any payment for any of it come in a year after the year of the sale, with the gain reported as the payments arrive (an installment sale)?
- Expr: `{"op":"input","source":"Does any payment for any of it come in a year after the year of the sale, with the gain reported as the payments arrive (an installment sale)?"}`
- Cite: [i1040sd] p. 6, Installment Sales, "Use Form 6252 to report the sale on the installment method. Also, use Form 6252 to report any payment received in 2025 from a sale made in an earlier year that you reported on the installment method." and "To elect out of the installment method, report the full amount of the gain on Form 8949" (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.installment_if_sold`

- **Authored helper label:** Whether a sale is reported on the installment method (Form 6252), asked only with a sale or trade of real estate or business property or a sale paid for over more than one year (false without one)
- **Encoded (Bool):** Choose — [helper "In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale." = true → helper "Does any payment for any of it come in a year after the year of the sale, with the gain reported as the payments arrive (an installment sale)?"] [helper "In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale." = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["sd.sold_other",{"const":true}],"op":"test"},"then":"sd.installment"},{"guard":{"eq":["sd.sold_other",{"const":false}],"op":"test"},"then":"sd.no"}],"op":"choose"}`
- Cite: [i1040sd] p. 6, Installment Sales, "Use Form 6252 to report the sale on the installment method. Also, use Form 6252 to report any payment received in 2025 from a sale made in an earlier year that you reported on the installment method." and "To elect out of the installment method, report the full amount of the gain on Form 8949" (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.like_kind`

- **Authored helper label:** Did you trade any of it for other real estate, putting off the tax on the gain (a like-kind exchange)?
- **Encoded (Bool):** Input — Did you trade any of it for other real estate, putting off the tax on the gain (a like-kind exchange)?
- Expr: `{"op":"input","source":"Did you trade any of it for other real estate, putting off the tax on the gain (a like-kind exchange)?"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Use Form 8824 to report like-kind exchanges." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.like_kind_if_sold`

- **Authored helper label:** Whether there was a like-kind exchange (Form 8824), asked only with a sale or trade of real estate or business property or a sale paid for over more than one year (false without one)
- **Encoded (Bool):** Choose — [helper "In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale." = true → helper "Did you trade any of it for other real estate, putting off the tax on the gain (a like-kind exchange)?"] [helper "In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale." = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["sd.sold_other",{"const":true}],"op":"test"},"then":"sd.like_kind"},{"guard":{"eq":["sd.sold_other",{"const":false}],"op":"test"},"then":"sd.no"}],"op":"choose"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Use Form 8824 to report like-kind exchanges." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.home_sale`

- **Authored helper label:** Was any of it your (or, on a joint return, your spouse's) main home, with a Form 1099-S for the sale or a gain you cannot exclude in full?
- **Encoded (Bool):** Input — Was any of it your (or, on a joint return, your spouse's) main home, with a Form 1099-S for the sale or a gain you cannot exclude in full?
- Expr: `{"op":"input","source":"Was any of it your (or, on a joint return, your spouse's) main home, with a Form 1099-S for the sale or a gain you cannot exclude in full?"}`
- Cite: [i1040sd] p. 2, Sale of Your Home, "Report the sale or exchange of your main home on Form 8949 if: • You can’t exclude all of your gain from income, or • You received a Form 1099-S for the sale or exchange." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.home_sale_if_sold`

- **Authored helper label:** Whether the sale of a main home must be reported on Form 8949 (a Form 1099-S, or gain beyond the exclusion), asked only with a sale or trade of real estate or business property or a sale paid for over more than one year (false without one)
- **Encoded (Bool):** Choose — [helper "In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale." = true → helper "Was any of it your (or, on a joint return, your spouse's) main home, with a Form 1099-S for the sale or a gain you cannot exclude in full?"] [helper "In 2025, did you (or, on a joint return, your spouse) sell or trade real estate or business property? Answer Yes too if any payment for anything you (or, on a joint return, your spouse) sold, in 2025 or before, comes in a year after the year of the sale." = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["sd.sold_other",{"const":true}],"op":"test"},"then":"sd.home_sale"},{"guard":{"eq":["sd.sold_other",{"const":false}],"op":"test"},"then":"sd.no"}],"op":"choose"}`
- Cite: [i1040sd] p. 2, Sale of Your Home, "Report the sale or exchange of your main home on Form 8949 if: • You can’t exclude all of your gain from income, or • You received a Form 1099-S for the sale or exchange." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.sec1256`

- **Authored helper label:** In 2025, did you (or, on a joint return, your spouse) trade futures, foreign currency contracts or options on a stock index (section 1256 contracts, shown in boxes 8 to 11 of a Form 1099-B), or hold offsetting positions taxed as a straddle?
- **Encoded (Bool):** Input — In 2025, did you (or, on a joint return, your spouse) trade futures, foreign currency contracts or options on a stock index (section 1256 contracts, shown in boxes 8 to 11 of a Form 1099-B), or hold offsetting positions taxed as a straddle?
- Expr: `{"op":"input","source":"In 2025, did you (or, on a joint return, your spouse) trade futures, foreign currency contracts or options on a stock index (section 1256 contracts, shown in boxes 8 to 11 of a Form 1099-B), or hold offsetting positions taxed as a straddle?"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Use Form 6781 to report gains and losses from section 1256 contracts and straddles."; f1099b p. 7, "Box 8. Shows the profit or (loss) realized on regulated futures, foreign currency, or Section 1256 option contracts closed during 2025." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.condemned`

- **Authored helper label:** In 2025, was your (or, on a joint return, your spouse's) business or investment property taken by a government, or sold under threat of that (a condemnation)?
- **Encoded (Bool):** Input — In 2025, was your (or, on a joint return, your spouse's) business or investment property taken by a government, or sold under threat of that (a condemnation)?
- Expr: `{"op":"input","source":"In 2025, was your (or, on a joint return, your spouse's) business or investment property taken by a government, or sold under threat of that (a condemnation)?"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "The involuntary conversion (other than from casualty or theft) of property used in a trade or business and capital assets held more than 1 year for business or profit." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.small_business_stock`

- **Authored helper label:** In 2025, did you (or, on a joint return, your spouse) lose money on stock that a small company issued to you, a loss you claim as an ordinary loss and not a capital loss (section 1244 or section 1242 stock)?
- **Encoded (Bool):** Input — In 2025, did you (or, on a joint return, your spouse) lose money on stock that a small company issued to you, a loss you claim as an ordinary loss and not a capital loss (section 1244 or section 1242 stock)?
- Expr: `{"op":"input","source":"In 2025, did you (or, on a joint return, your spouse) lose money on stock that a small company issued to you, a loss you claim as an ordinary loss and not a capital loss (section 1244 or section 1242 stock)?"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Ordinary loss on the sale, exchange, or worthlessness of small business investment company (section 1242) stock." and "Ordinary loss on the sale, exchange, or worthlessness of small business (section 1244) stock." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.trader_election`

- **Authored helper label:** Do you (or, on a joint return, your spouse) trade securities or commodities as a business, under a mark-to-market election made in an earlier year?
- **Encoded (Bool):** Input — Do you (or, on a joint return, your spouse) trade securities or commodities as a business, under a mark-to-market election made in an earlier year?
- Expr: `{"op":"input","source":"Do you (or, on a joint return, your spouse) trade securities or commodities as a business, under a mark-to-market election made in an earlier year?"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Ordinary gain or loss on securities or commodities held in connection with your trading business, if you previously made a mark-to-market election." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.f2439`

- **Authored helper label:** Did a mutual fund or a real estate investment trust (REIT) send you (or, on a joint return, your spouse) a Form 2439 for 2025, a notice of gains it kept and paid tax on?
- **Encoded (Bool):** Input — Did a mutual fund or a real estate investment trust (REIT) send you (or, on a joint return, your spouse) a Form 2439 for 2025, a notice of gains it kept and paid tax on?
- Expr: `{"op":"input","source":"Did a mutual fund or a real estate investment trust (REIT) send you (or, on a joint return, your spouse) a Form 2439 for 2025, a notice of gains it kept and paid tax on?"}`
- Cite: [i1040sd] p. 6, "Include on Schedule D, line 11, the amount from box 1a of Form 2439." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.f2439_if_dividends`

- **Authored helper label:** Whether a fund or REIT sent a Form 2439 (undistributed long-term capital gains), asked only when you or your spouse received dividends or other distributions (false otherwise)
- **Encoded (Bool):** Choose — [div helper "In 2025, did you (or, on a joint return, your spouse) own shares of a company or a fund outside a retirement account, or get a Form 1099-DIV?" = true → helper "Did a mutual fund or a real estate investment trust (REIT) send you (or, on a joint return, your spouse) a Form 2439 for 2025, a notice of gains it kept and paid tax on?"] [div helper "In 2025, did you (or, on a joint return, your spouse) own shares of a company or a fund outside a retirement account, or get a Form 1099-DIV?" = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["div.any",{"const":true}],"op":"test"},"then":"sd.f2439"},{"guard":{"eq":["div.any",{"const":false}],"op":"test"},"then":"sd.no"}],"op":"choose"}`
- Cite: [i1040sd] p. 6, "Include on Schedule D, line 11, the amount from box 1a of Form 2439." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.casualty`

- **Authored helper label:** In 2025, was your (or, on a joint return, your spouse's) property damaged, destroyed or stolen, leaving a loss that insurance did not cover or an insurance payment above what the property cost?
- **Encoded (Bool):** Input — In 2025, was your (or, on a joint return, your spouse's) property damaged, destroyed or stolen, leaving a loss that insurance did not cover or an insurance payment above what the property cost?
- Expr: `{"op":"input","source":"In 2025, was your (or, on a joint return, your spouse's) property damaged, destroyed or stolen, leaving a loss that insurance did not cover or an insurance payment above what the property cost?"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Use Form 4684 to report involuntary conversions of property due to casualty or theft." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.qof`

- **Authored helper label:** Did you (or, on a joint return, your spouse) own an investment in an opportunity zone fund (QOF) at any time in 2025, or put off tax on a 2025 gain by investing in one?
- **Encoded (Bool):** Input — Did you (or, on a joint return, your spouse) own an investment in an opportunity zone fund (QOF) at any time in 2025, or put off tax on a 2025 gain by investing in one?
- Expr: `{"op":"input","source":"Did you (or, on a joint return, your spouse) own an investment in an opportunity zone fund (QOF) at any time in 2025, or put off tax on a 2025 gain by investing in one?"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Use Form 8997 to report each QOF investment you held at the beginning and end of the tax year and the deferred gains associated with each investment. Also, use Form 8997 to report any capital gains you are deferring by investing in a QOF during the tax year and any QOF investment you disposed of during the tax year."; i8949 p. 12, "you will need to complete a Form 8997 for each year you hold the investment"; i1040gi p. 31, Line 7a, Exception 1, "You don’t have to file Form 8949 or Schedule D if you aren’t deferring any capital gain by investing in a qualified opportunity fund" (2025; printed date 2025-12-11; sha256 650643a6)

## (helper) — `sd.other_forms`

- **Authored helper label:** Are there gains or losses from (or that belong on) Forms 4797, 2439, 6252, 4684, 6781 or 8824, or an investment in a qualified opportunity fund (Form 8997)? Count section 1256 contracts and a casualty or theft of property whether you held the property directly or through an entity.
- **Encoded (Bool):** (helper "Whether property sold or traded was business, rental or mineral property (Form 4797), asked only with a sale or trade of real estate or business property or a sale paid for over more than one year (false without one)" = true or helper "Whether a sale is reported on the installment method (Form 6252), asked only with a sale or trade of real estate or business property or a sale paid for over more than one year (false without one)" = true or helper "Whether there was a like-kind exchange (Form 8824), asked only with a sale or trade of real estate or business property or a sale paid for over more than one year (false without one)" = true or helper "In 2025, did you (or, on a joint return, your spouse) trade futures, foreign currency contracts or options on a stock index (section 1256 contracts, shown in boxes 8 to 11 of a Form 1099-B), or hold offsetting positions taxed as a straddle?" = true or helper "In 2025, was your (or, on a joint return, your spouse's) business or investment property taken by a government, or sold under threat of that (a condemnation)?" = true or helper "In 2025, did you (or, on a joint return, your spouse) lose money on stock that a small company issued to you, a loss you claim as an ordinary loss and not a capital loss (section 1244 or section 1242 stock)?" = true or helper "Do you (or, on a joint return, your spouse) trade securities or commodities as a business, under a mark-to-market election made in an earlier year?" = true or helper "Whether a fund or REIT sent a Form 2439 (undistributed long-term capital gains), asked only when you or your spouse received dividends or other distributions (false otherwise)" = true or helper "In 2025, was your (or, on a joint return, your spouse's) property damaged, destroyed or stolen, leaving a loss that insurance did not cover or an insurance payment above what the property cost?" = true or helper "Did you (or, on a joint return, your spouse) own an investment in an opportunity zone fund (QOF) at any time in 2025, or put off tax on a 2025 gain by investing in one?" = true)
- Expr: `{"any":[{"eq":["sd.business_property_if_sold",{"const":true}],"op":"test"},{"eq":["sd.installment_if_sold",{"const":true}],"op":"test"},{"eq":["sd.like_kind_if_sold",{"const":true}],"op":"test"},{"eq":["sd.sec1256",{"const":true}],"op":"test"},{"eq":["sd.condemned",{"const":true}],"op":"test"},{"eq":["sd.small_business_stock",{"const":true}],"op":"test"},{"eq":["sd.trader_election",{"const":true}],"op":"test"},{"eq":["sd.f2439_if_dividends",{"const":true}],"op":"test"},{"eq":["sd.casualty",{"const":true}],"op":"test"},{"eq":["sd.qof",{"const":true}],"op":"test"}],"op":"test"}`
- Cite: [i1040sd] p. 1, Other Forms You May Have To File, "Use Form 8997 to report each QOF investment you held at the beginning and end of the tax year", "Use Form 4797 to report the following.", "The involuntary conversion (other than from casualty or theft) of property used in a trade or business", "Ordinary loss on the sale, exchange, or worthlessness of small business (section 1244) stock.", "Ordinary gain or loss on securities or commodities held in connection with your trading business, if you previously made a mark-to-market election.", "Use Form 4684 to report involuntary conversions of property due to casualty or theft.", "Use Form 6781 to report gains and losses from section 1256 contracts and straddles.", "Use Form 8824 to report like-kind exchanges."; p. 6, Installment Sales, "Use Form 6252 to report the sale on the installment method"; p. 6, "Include on Schedule D, line 11, the amount from box 1a of Form 2439." (2025; printed date 2025-12-11; sha256 650643a6)

## (gate) — `sd.route_each`

- **Authored helper label:** Do you want to choose, sale by sale, between listing a sale on Form 8949 and adding it to a total on Schedule D? The tax is the same either way; with a No, every sale is listed.
- **Encoded (Bool):** Input — Do you want to choose, sale by sale, between listing a sale on Form 8949 and adding it to a total on Schedule D? The tax is the same either way; with a No, every sale is listed.
- Expr: `{"op":"input","source":"Do you want to choose, sale by sale, between listing a sale on Form 8949 and adding it to a total on Schedule D? The tax is the same either way; with a No, every sale is listed."}`
- Cite: [i1040sd] p. 10, lines 1a and 8a (2025; printed date 2025-12-11; sha256 650643a6)

## (helper) — `sd.special_any`

- **Authored helper label:** Does any of the following apply to any of the sales you listed?

  Does any of them involve:
  - collectibles (works of art, rugs, antiques, metals such as gold, silver or platinum bullion, including shares of an exchange-traded fund or trust that holds gold, silver, platinum or other metals, gems, stamps, coins, alcoholic beverages or other tangible property of that kind)
  - a non-fungible token (NFT) whose underlying asset is a collectible, such as an NFT that represents ownership of a work of art or a gem
  - qualified small business stock with a section 1202 exclusion
  - depreciable real property (section 1250 property: generally, real property for which depreciation was allowed or allowable (claimed, or that you could have claimed), such as a home you once rented out or used in part as a home office)
  - an interest in a partnership, S corporation or trust (including S corporation stock) that holds collectibles or section 1250 property directly or through another entity, such as stock of an S corporation that owns art or gold worth more than its cost
  - a loss on stock held 1 year or less on which you received an extraordinary dividend (one that equals or exceeds 10% of your basis in the stock, 5% for preferred stock) reported as a qualified dividend
  - a gain from a constructive ownership transaction on a financial asset (an interest in a partnership, S corporation, trust, mutual fund or REIT), such as a forward contract to acquire it
  - an applicable partnership interest (an interest in a partnership held in connection with the performance of substantial services in an applicable trade or business, such as a carried interest) held 3 years or less
  - a position held as part of a conversion transaction (one whose expected return is substantially all due to the time value of your net investment, such as buying property and at the same time agreeing to sell it at a set price)

  Or does any of them dispose of an investment in a qualified opportunity fund (QOF), or is any of its gain deferred by an investment in a QOF?
- **Encoded (Bool):** Input — Does any of the following apply to any of the sales you listed?

  Does any of them involve:
  - collectibles (works of art, rugs, antiques, metals such as gold, silver or platinum bullion, including shares of an exchange-traded fund or trust that holds gold, silver, platinum or other metals, gems, stamps, coins, alcoholic beverages or other tangible property of that kind)
  - a non-fungible token (NFT) whose underlying asset is a collectible, such as an NFT that represents ownership of a work of art or a gem
  - qualified small business stock with a section 1202 exclusion
  - depreciable real property (section 1250 property: generally, real property for which depreciation was allowed or allowable (claimed, or that you could have claimed), such as a home you once rented out or used in part as a home office)
  - an interest in a partnership, S corporation or trust (including S corporation stock) that holds collectibles or section 1250 property directly or through another entity, such as stock of an S corporation that owns art or gold worth more than its cost
  - a loss on stock held 1 year or less on which you received an extraordinary dividend (one that equals or exceeds 10% of your basis in the stock, 5% for preferred stock) reported as a qualified dividend
  - a gain from a constructive ownership transaction on a financial asset (an interest in a partnership, S corporation, trust, mutual fund or REIT), such as a forward contract to acquire it
  - an applicable partnership interest (an interest in a partnership held in connection with the performance of substantial services in an applicable trade or business, such as a carried interest) held 3 years or less
  - a position held as part of a conversion transaction (one whose expected return is substantially all due to the time value of your net investment, such as buying property and at the same time agreeing to sell it at a set price)

  Or does any of them dispose of an investment in a qualified opportunity fund (QOF), or is any of its gain deferred by an investment in a QOF?
- Interpretation: amb.2025.nft_collectible
- Expr: `{"op":"input","source":"Does any of the following apply to any of the sales you listed?\n\nDoes any of them involve:\n- collectibles (works of art, rugs, antiques, metals such as gold, silver or platinum bullion, including shares of an exchange-traded fund or trust that holds gold, silver, platinum or other metals, gems, stamps, coins, alcoholic beverages or other tangible property of that kind)\n- a non-fungible token (NFT) whose underlying asset is a collectible, such as an NFT that represents ownership of a work of art or a gem\n- qualified small business stock with a section 1202 exclusion\n- depreciable real property (section 1250 property: generally, real property for which depreciation was allowed or allowable (claimed, or that you could have claimed), such as a home you once rented out or used in part as a home office)\n- an interest in a partnership, S corporation or trust (including S corporation stock) that holds collectibles or section 1250 property directly or through another entity, such as stock of an S corporation that owns art or gold worth more than its cost\n- a loss on stock held 1 year or less on which you received an extraordinary dividend (one that equals or exceeds 10% of your basis in the stock, 5% for preferred stock) reported as a qualified dividend\n- a gain from a constructive ownership transaction on a financial asset (an interest in a partnership, S corporation, trust, mutual fund or REIT), such as a forward contract to acquire it\n- an applicable partnership interest (an interest in a partnership held in connection with the performance of substantial services in an applicable trade or business, such as a carried interest) held 3 years or less\n- a position held as part of a conversion transaction (one whose expected return is substantially all due to the time value of your net investment, such as buying property and at the same time agreeing to sell it at a set price)\n\nOr does any of them dispose of an investment in a qualified opportunity fund (QOF), or is any of its gain deferred by an investment in a QOF?"}`
- Cite: [i1040sd] pp. 11–12, lines 18 and 19; p. 11, Line 19, "section 1250 property (generally, real property that you depreciated)"; p. 12, "Figure the smaller of (a) the depreciation allowed or allowable, or (b) the total gain for the sale."; p. 11, line 18, "Include on the worksheet any gain (but not loss) from the sale or exchange of an interest in a partnership, S corporation, or trust held for more than 1 year and attributable to unrealized appreciation of collectibles."; p. 12, line 19, "You reported a long-term capital gain from the sale or exchange of an interest in a partnership that owned section 1250 property"; p. 10, Disposal of QOF Investment, "If you disposed of any investment in a QOF during the tax year, check the box on page 1 of Schedule D and see the Instructions for Form 8949 for additional reporting requirements."; p. 4, "If qualified dividends that you reported on Form 1040, 1040-SR, or 1040-NR, line 3a, include extraordinary dividends, any loss on the sale or exchange of the stock is a long-term capital loss to the extent of the extraordinary dividends. An extraordinary dividend is a dividend that equals or exceeds 10% (5% in the case of preferred stock) of your basis in the stock."; i8949 p. 3, Section 1061 Reporting, "Section 1061 recharacterizes certain long-term capital gains of a partner that holds one or more applicable partnership interests as short-term capital gains"; p550 p. 78, Conversion Transactions, "Generally, all or part of a gain on a conversion transaction is treated as ordinary income", "Substantially all of your expected return from the transaction is due to the time value of your net investment"; p550 p. 79, Gains From Certain Constructive Ownership Transactions, "all or part of the gain may be treated instead as ordinary income" and Financial asset, "any equity interest in a pass-through entity"; i1040gi p. 15, Digital Assets, "digital assets include non-fungible tokens (NFTs)" (2025; printed date 2025-12-11; sha256 650643a6)

## (helper) — `sd.carryover`

- **Authored helper label:** Did line 21 of your 2024 Schedule D show a loss, or would it have, on a correct 2024 return, if you filed none or left a loss off?
- **Encoded (Bool):** Input — Did line 21 of your 2024 Schedule D show a loss, or would it have, on a correct 2024 return, if you filed no 2024 return or Schedule D or left a capital loss off it? On a 2025 joint return, answer for your 2024 joint return, or for either spouse's separate 2024 return.
- Expr: `{"op":"input","source":"Did line 21 of your 2024 Schedule D show a loss, or would it have, on a correct 2024 return, if you filed no 2024 return or Schedule D or left a capital loss off it? On a 2025 joint return, answer for your 2024 joint return, or for either spouse's separate 2024 return."}`
- Cite: [i1040sd] p. 10, Capital Loss Carryover Worksheet—Lines 6 and 14, "Use this worksheet to figure your capital loss carryovers from 2024 to 2025 if your 2024 Schedule D, line 21, is a loss", "Otherwise, you don’t have any carryovers"; p550 p. 102, Capital loss carryover, "you must take the current year's allowable deduction into account, whether or not you claimed it and whether or not you filed a return for the current year" (2025; printed date 2025-12-11; sha256 650643a6)

## (helper) — `sd.distributions`

- **Authored helper label:** Capital gain distributions, generally Form 1099-DIV box 2a
- **Encoded (NonNegDollars):** Input — Capital gain distributions, generally Form 1099-DIV box 2a
- Expr: `{"op":"input","source":"Capital gain distributions, generally Form 1099-DIV box 2a"}`
- Cite: [i1040sd] p. 11, line 13 (2025; printed date 2025-12-11; sha256 650643a6)

## (helper) — `sd.line18`

- **Authored helper label:** Line 18. 28% Rate Gain Worksheet result, or zero when line 17 is No (lines 18 through 21 skipped)
- **Encoded (NonNegDollars):** Choose — [line 17 = true → g28 line 7] [line 17 = false → helper "No amount on an inapplicable line"]
- Expr: `{"alternatives":[{"guard":{"eq":["sd.line17",{"const":true}],"op":"test"},"then":"g28.line7"},{"guard":{"eq":["sd.line17",{"const":false}],"op":"test"},"then":"sd.zero"}],"op":"choose"}`
- Cite: [i1040sd] p. 11, Line 18, "If you checked “Yes” on line 17, complete the 28% Rate Gain Worksheet"; f1040sd p. 2, line 17, "No. Skip lines 18 through 21, and go to line 22" (2025; printed date 2025-12-11; sha256 650643a6)

## (helper) — `sd.line19`

- **Authored helper label:** Line 19. Unrecaptured Section 1250 Gain Worksheet result, or zero when line 17 is No (lines 18 through 21 skipped)
- **Encoded (NonNegDollars):** Choose — [line 17 = true → u1250 line 18] [line 17 = false → helper "No amount on an inapplicable line"]
- Expr: `{"alternatives":[{"guard":{"eq":["sd.line17",{"const":true}],"op":"test"},"then":"u1250.line18"},{"guard":{"eq":["sd.line17",{"const":false}],"op":"test"},"then":"sd.zero"}],"op":"choose"}`
- Cite: [i1040sd] pp. 11–12, Line 19, "If you checked “Yes” on line 17, complete the Unrecaptured Section 1250 Gain Worksheet"; f1040sd p. 2, line 17, "No. Skip lines 18 through 21, and go to line 22" (2025; printed date 2025-12-11; sha256 650643a6)

## (helper) — `sd.filing4952`

- **Authored helper label:** Are you filing Form 4952?
- **Encoded (Bool):** Enter the amount from f4952 helper "Form 4952 is used and must be filed (for an election, or to claim interest when the exception does not apply)".
- Expr: `{"from":"f4952.required","op":"copy"}`
- Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.investment_election`

- **Authored helper label:** Form 4952 line 4g (supplied subtotal; Form 4952 deferred to Stage 4)
- **Encoded (NonNegDollars):** Enter the amount from f4952 helper "The validated line 4g election when an amount is entered on line 4g; zero otherwise".
- Expr: `{"from":"f4952.election","op":"copy"}`
- Cite: [i1040sd] p. 15, Schedule D Tax Worksheet, applicability (2025; printed date 2025-12-11; sha256 650643a6)

## (helper) — `sd.count`

- **Authored helper label:** Count screened transactions
- **Encoded (Count):** Add sales.one over every confirmed sales entry, within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.home_sale_if_sold is true, cannot complete Form 8949, sale of your main home. Report the sale of your main home on Form 8949, with code H and the excluded gain in column (g), or with code L for a loss on a home sold with a Form 1099-S. This tool does not prepare it. Cite: [i8949] p. 9, code H, "Report the sale or exchange on Form 8949 as you would if you weren't taking the exclusion. Then enter the amount of excluded (nontaxable) gain as a negative number (in parentheses) in column (g)."; i1040sd p. 2, How To Report the Sale of Your Main Home (2025; printed date 2026-01-20; sha256 f077991c)
- **Refusal:** when sd.other_forms is true, cannot complete Schedule D additional source forms. Prepare the required source forms; their gains/losses are outside the supported securities slice. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.one","op":"sum_over"}`
- Cite: [f1040sd] p. 1, Capital Gains and Losses, "Use Form 8949 to list your transactions for lines 1b, 2, 3, 8b, 9, and 10" (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.screen`

- **Authored helper label:** Transaction screening dependency
- **Encoded (Bool):** helper "Count screened transactions" < 0 (a count)
- Note: Structural propagation gate: a valid Count is never negative, so true is unreachable. Unknown or refused transaction screening propagates through this test before any category filter can omit a transaction.
- Expr: `{"lt":["sd.count",{"const":0,"type":"Count"}],"op":"test"}`
- Cite: [f1040sd] p. 1, Capital Gains and Losses, "Use Form 8949 to list your transactions for lines 1b, 2, 3, 8b, 9, and 10" (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.filed`

- **Authored helper label:** Schedule D required for entered sales, special distribution gains or a capital loss carryover
- **Encoded (Bool):** (helper "Count screened transactions" > 0 (a count) or div helper "Unrecaptured section 1250 gain, box 2b, when capital gain distributions (box 2a) are above zero and a Form 1099-DIV shows an amount in one of the less common boxes; zero otherwise" > $0 or div helper "Collectibles (28%) gain, box 2d, when capital gain distributions (box 2a) are above zero and a Form 1099-DIV shows an amount in one of the less common boxes; zero otherwise" > $0 or line 6 < $0 or line 14 < $0)
- Expr: `{"any":[{"gt":["sd.count",{"const":0,"type":"Count"}],"op":"test"},{"gt":["div.box2b_if_capital_gain",{"const":0}],"op":"test"},{"gt":["div.box2d_if_capital_gain",{"const":0}],"op":"test"},{"lt":["sd.line6",{"const":0}],"op":"test"},{"lt":["sd.line14",{"const":0}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 31, Line 7a, "If you sold a capital asset, such as a stock, bond, or digital asset, you must complete and attach Form 8949 and Schedule D", "None of the Form(s) 1099-DIV (or substitute statements) have an amount in box 2b (unrecaptured section 1250 gain), box 2c (section 1202 gain), or box 2d (collectibles (28%) gain)", "You have no capital losses" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `sd.zero`

- **Authored helper label:** No amount on an inapplicable line
- **Encoded (NonNegDollars):** Enter $0 (sales.zero).
- Expr: `{"op":"param","ref":"sales.zero"}`
- Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)

## 1a(d) — `sd.line1a.d`

- **IRS:** Line 1a, column (d) totals
- **Encoded (NonNegDollars):** Add sales.proceeds over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'A' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'G') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'aggregate', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.proceeds","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"A"}],"op":"test"},{"eq":["sales.box",{"const":"G"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"aggregate"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 1a, column (d), "Totals for all short-term transactions reported on Form 1099-B or Form 1099-DA for which basis was reported to the IRS and for which you have no adjustments", "(d) Proceeds (sales price)" (2025; created 2025-10-06; sha256 90564c8b)

## 1a(e) — `sd.line1a.e`

- **IRS:** Line 1a, column (e) totals
- **Encoded (NonNegDollars):** Add sales.e over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'A' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'G') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'aggregate', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.e","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"A"}],"op":"test"},{"eq":["sales.box",{"const":"G"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"aggregate"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 1a, column (e), "Totals for all short-term transactions reported on Form 1099-B or Form 1099-DA for which basis was reported to the IRS and for which you have no adjustments", "(e) Cost (or other basis)" (2025; created 2025-10-06; sha256 90564c8b)

## 1a(g) — `sd.line1a.g`

- **IRS:** Line 1a, column (g) totals
- **Encoded (Dollars):** Add sales.g over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'A' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'G') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'aggregate', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.g","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"A"}],"op":"test"},{"eq":["sales.box",{"const":"G"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"aggregate"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 1a, column (g), "Totals for all short-term transactions reported on Form 1099-B or Form 1099-DA for which basis was reported to the IRS and for which you have no adjustments", "(g) Adjustments to gain or loss from Form(s) 8949, Part I, line 2, column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 1a(h) — `sd.line1a.h`

- **IRS:** Line 1a, column (h) totals
- **Encoded (Dollars):** Add sales.h over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'A' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'G') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'aggregate', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.h","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"A"}],"op":"test"},{"eq":["sales.box",{"const":"G"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"aggregate"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 1a, column (h), "Totals for all short-term transactions reported on Form 1099-B or Form 1099-DA for which basis was reported to the IRS and for which you have no adjustments", "(h) Gain or (loss) Subtract column (e) from column (d) and combine the result with column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 1b(d) — `sd.line1b.d`

- **IRS:** Line 1b, column (d) totals
- **Encoded (NonNegDollars):** Add sales.proceeds over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'A' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'G') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.proceeds","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"A"}],"op":"test"},{"eq":["sales.box",{"const":"G"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 1b, column (d), "Totals for all transactions reported on Form(s) 8949 with Box A or Box G checked", "(d) Proceeds (sales price)" (2025; created 2025-10-06; sha256 90564c8b)

## 1b(e) — `sd.line1b.e`

- **IRS:** Line 1b, column (e) totals
- **Encoded (NonNegDollars):** Add sales.e over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'A' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'G') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.e","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"A"}],"op":"test"},{"eq":["sales.box",{"const":"G"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 1b, column (e), "Totals for all transactions reported on Form(s) 8949 with Box A or Box G checked", "(e) Cost (or other basis)" (2025; created 2025-10-06; sha256 90564c8b)

## 1b(g) — `sd.line1b.g`

- **IRS:** Line 1b, column (g) totals
- **Encoded (Dollars):** Add sales.g over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'A' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'G') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.g","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"A"}],"op":"test"},{"eq":["sales.box",{"const":"G"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 1b, column (g), "Totals for all transactions reported on Form(s) 8949 with Box A or Box G checked", "(g) Adjustments to gain or loss from Form(s) 8949, Part I, line 2, column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 1b(h) — `sd.line1b.h`

- **IRS:** Line 1b, column (h) totals
- **Encoded (Dollars):** Add sales.h over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'A' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'G') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.h","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"A"}],"op":"test"},{"eq":["sales.box",{"const":"G"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 1b, column (h), "Totals for all transactions reported on Form(s) 8949 with Box A or Box G checked", "(h) Gain or (loss) Subtract column (e) from column (d) and combine the result with column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 2(d) — `sd.line2.d`

- **IRS:** Line 2, column (d) totals
- **Encoded (NonNegDollars):** Add sales.proceeds over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'B' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'H') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.proceeds","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"B"}],"op":"test"},{"eq":["sales.box",{"const":"H"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 2, column (d), "Totals for all transactions reported on Form(s) 8949 with Box B or Box H checked", "(d) Proceeds (sales price)" (2025; created 2025-10-06; sha256 90564c8b)

## 2(e) — `sd.line2.e`

- **IRS:** Line 2, column (e) totals
- **Encoded (NonNegDollars):** Add sales.e over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'B' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'H') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.e","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"B"}],"op":"test"},{"eq":["sales.box",{"const":"H"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 2, column (e), "Totals for all transactions reported on Form(s) 8949 with Box B or Box H checked", "(e) Cost (or other basis)" (2025; created 2025-10-06; sha256 90564c8b)

## 2(g) — `sd.line2.g`

- **IRS:** Line 2, column (g) totals
- **Encoded (Dollars):** Add sales.g over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'B' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'H') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.g","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"B"}],"op":"test"},{"eq":["sales.box",{"const":"H"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 2, column (g), "Totals for all transactions reported on Form(s) 8949 with Box B or Box H checked", "(g) Adjustments to gain or loss from Form(s) 8949, Part I, line 2, column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 2(h) — `sd.line2.h`

- **IRS:** Line 2, column (h) totals
- **Encoded (Dollars):** Add sales.h over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'B' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'H') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.h","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"B"}],"op":"test"},{"eq":["sales.box",{"const":"H"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 2, column (h), "Totals for all transactions reported on Form(s) 8949 with Box B or Box H checked", "(h) Gain or (loss) Subtract column (e) from column (d) and combine the result with column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 3(d) — `sd.line3.d`

- **IRS:** Line 3, column (d) totals
- **Encoded (NonNegDollars):** Add sales.proceeds over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'C' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'I') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.proceeds","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"C"}],"op":"test"},{"eq":["sales.box",{"const":"I"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 3, column (d), "Totals for all transactions reported on Form(s) 8949 with Box C or Box I checked", "(d) Proceeds (sales price)" (2025; created 2025-10-06; sha256 90564c8b)

## 3(e) — `sd.line3.e`

- **IRS:** Line 3, column (e) totals
- **Encoded (NonNegDollars):** Add sales.e over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'C' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'I') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.e","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"C"}],"op":"test"},{"eq":["sales.box",{"const":"I"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 3, column (e), "Totals for all transactions reported on Form(s) 8949 with Box C or Box I checked", "(e) Cost (or other basis)" (2025; created 2025-10-06; sha256 90564c8b)

## 3(g) — `sd.line3.g`

- **IRS:** Line 3, column (g) totals
- **Encoded (Dollars):** Add sales.g over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'C' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'I') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.g","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"C"}],"op":"test"},{"eq":["sales.box",{"const":"I"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 3, column (g), "Totals for all transactions reported on Form(s) 8949 with Box C or Box I checked", "(g) Adjustments to gain or loss from Form(s) 8949, Part I, line 2, column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 3(h) — `sd.line3.h`

- **IRS:** Line 3, column (h) totals
- **Encoded (Dollars):** Add sales.h over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'C' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'I') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.h","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"C"}],"op":"test"},{"eq":["sales.box",{"const":"I"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part I, line 3, column (h), "Totals for all transactions reported on Form(s) 8949 with Box C or Box I checked", "(h) Gain or (loss) Subtract column (e) from column (d) and combine the result with column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 8a(d) — `sd.line8a.d`

- **IRS:** Line 8a, column (d) totals
- **Encoded (NonNegDollars):** Add sales.proceeds over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'D' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'J') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'aggregate', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.proceeds","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"D"}],"op":"test"},{"eq":["sales.box",{"const":"J"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"aggregate"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 8a, column (d), "Totals for all long-term transactions reported on Form 1099-B or Form 1099-DA for which basis was reported to the IRS and for which you have no adjustments", "(d) Proceeds (sales price)" (2025; created 2025-10-06; sha256 90564c8b)

## 8a(e) — `sd.line8a.e`

- **IRS:** Line 8a, column (e) totals
- **Encoded (NonNegDollars):** Add sales.e over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'D' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'J') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'aggregate', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.e","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"D"}],"op":"test"},{"eq":["sales.box",{"const":"J"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"aggregate"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 8a, column (e), "Totals for all long-term transactions reported on Form 1099-B or Form 1099-DA for which basis was reported to the IRS and for which you have no adjustments", "(e) Cost (or other basis)" (2025; created 2025-10-06; sha256 90564c8b)

## 8a(g) — `sd.line8a.g`

- **IRS:** Line 8a, column (g) totals
- **Encoded (Dollars):** Add sales.g over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'D' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'J') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'aggregate', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.g","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"D"}],"op":"test"},{"eq":["sales.box",{"const":"J"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"aggregate"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 8a, column (g), "Totals for all long-term transactions reported on Form 1099-B or Form 1099-DA for which basis was reported to the IRS and for which you have no adjustments", "(g) Adjustments to gain or loss from Form(s) 8949, Part II, line 2, column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 8a(h) — `sd.line8a.h`

- **IRS:** Line 8a, column (h) totals
- **Encoded (Dollars):** Add sales.h over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'D' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'J') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'aggregate', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.h","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"D"}],"op":"test"},{"eq":["sales.box",{"const":"J"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"aggregate"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 8a, column (h), "Totals for all long-term transactions reported on Form 1099-B or Form 1099-DA for which basis was reported to the IRS and for which you have no adjustments", "(h) Gain or (loss) Subtract column (e) from column (d) and combine the result with column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 8b(d) — `sd.line8b.d`

- **IRS:** Line 8b, column (d) totals
- **Encoded (NonNegDollars):** Add sales.proceeds over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'D' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'J') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.proceeds","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"D"}],"op":"test"},{"eq":["sales.box",{"const":"J"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 8b, column (d), "Totals for all transactions reported on Form(s) 8949 with Box D or Box J checked", "(d) Proceeds (sales price)" (2025; created 2025-10-06; sha256 90564c8b)

## 8b(e) — `sd.line8b.e`

- **IRS:** Line 8b, column (e) totals
- **Encoded (NonNegDollars):** Add sales.e over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'D' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'J') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.e","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"D"}],"op":"test"},{"eq":["sales.box",{"const":"J"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 8b, column (e), "Totals for all transactions reported on Form(s) 8949 with Box D or Box J checked", "(e) Cost (or other basis)" (2025; created 2025-10-06; sha256 90564c8b)

## 8b(g) — `sd.line8b.g`

- **IRS:** Line 8b, column (g) totals
- **Encoded (Dollars):** Add sales.g over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'D' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'J') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.g","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"D"}],"op":"test"},{"eq":["sales.box",{"const":"J"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 8b, column (g), "Totals for all transactions reported on Form(s) 8949 with Box D or Box J checked", "(g) Adjustments to gain or loss from Form(s) 8949, Part II, line 2, column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 8b(h) — `sd.line8b.h`

- **IRS:** Line 8b, column (h) totals
- **Encoded (Dollars):** Add sales.h over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'D' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'J') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.h","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"D"}],"op":"test"},{"eq":["sales.box",{"const":"J"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 8b, column (h), "Totals for all transactions reported on Form(s) 8949 with Box D or Box J checked", "(h) Gain or (loss) Subtract column (e) from column (d) and combine the result with column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 9(d) — `sd.line9.d`

- **IRS:** Line 9, column (d) totals
- **Encoded (NonNegDollars):** Add sales.proceeds over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'E' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'K') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.proceeds","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"E"}],"op":"test"},{"eq":["sales.box",{"const":"K"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 9, column (d), "Totals for all transactions reported on Form(s) 8949 with Box E or Box K checked", "(d) Proceeds (sales price)" (2025; created 2025-10-06; sha256 90564c8b)

## 9(e) — `sd.line9.e`

- **IRS:** Line 9, column (e) totals
- **Encoded (NonNegDollars):** Add sales.e over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'E' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'K') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.e","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"E"}],"op":"test"},{"eq":["sales.box",{"const":"K"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 9, column (e), "Totals for all transactions reported on Form(s) 8949 with Box E or Box K checked", "(e) Cost (or other basis)" (2025; created 2025-10-06; sha256 90564c8b)

## 9(g) — `sd.line9.g`

- **IRS:** Line 9, column (g) totals
- **Encoded (Dollars):** Add sales.g over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'E' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'K') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.g","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"E"}],"op":"test"},{"eq":["sales.box",{"const":"K"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 9, column (g), "Totals for all transactions reported on Form(s) 8949 with Box E or Box K checked", "(g) Adjustments to gain or loss from Form(s) 8949, Part II, line 2, column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 9(h) — `sd.line9.h`

- **IRS:** Line 9, column (h) totals
- **Encoded (Dollars):** Add sales.h over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'E' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'K') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.h","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"E"}],"op":"test"},{"eq":["sales.box",{"const":"K"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 9, column (h), "Totals for all transactions reported on Form(s) 8949 with Box E or Box K checked", "(h) Gain or (loss) Subtract column (e) from column (d) and combine the result with column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 10(d) — `sd.line10.d`

- **IRS:** Line 10, column (d) totals
- **Encoded (NonNegDollars):** Add sales.proceeds over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'F' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'L') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.proceeds","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"F"}],"op":"test"},{"eq":["sales.box",{"const":"L"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 10, column (d), "Totals for all transactions reported on Form(s) 8949 with Box F or Box L checked", "(d) Proceeds (sales price)" (2025; created 2025-10-06; sha256 90564c8b)

## 10(e) — `sd.line10.e`

- **IRS:** Line 10, column (e) totals
- **Encoded (NonNegDollars):** Add sales.e over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'F' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'L') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.e","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"F"}],"op":"test"},{"eq":["sales.box",{"const":"L"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 10, column (e), "Totals for all transactions reported on Form(s) 8949 with Box F or Box L checked", "(e) Cost (or other basis)" (2025; created 2025-10-06; sha256 90564c8b)

## 10(g) — `sd.line10.g`

- **IRS:** Line 10, column (g) totals
- **Encoded (Dollars):** Add sales.g over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'F' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'L') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.g","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"F"}],"op":"test"},{"eq":["sales.box",{"const":"L"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 10, column (g), "Totals for all transactions reported on Form(s) 8949 with Box F or Box L checked", "(g) Adjustments to gain or loss from Form(s) 8949, Part II, line 2, column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 10(h) — `sd.line10.h`

- **IRS:** Line 10, column (h) totals
- **Encoded (Dollars):** Add sales.h over every confirmed sales entry for which (helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'F' or helper "Classification from records: A/B/C short-term (held 1 year or less), D/E/F long-term (held more than 1 year); G–L digital assets." = 'L') and helper "Where this sale is reported, asked only when you choose sale by sale between Form 8949 and the Schedule D totals (otherwise listed on Form 8949)" = 'detail', within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when sd.screen is true, cannot complete Schedule D. Resolve transaction screening before calculating totals. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"collection":"sales","field":"sales.h","op":"sum_over","where":{"all":[{"any":[{"eq":["sales.box",{"const":"F"}],"op":"test"},{"eq":["sales.box",{"const":"L"}],"op":"test"}],"op":"test"},{"eq":["sales.route_if_chosen",{"const":"detail"}],"op":"test"}],"op":"test"}}`
- Cite: [f1040sd] p. 1, Part II, line 10, column (h), "Totals for all transactions reported on Form(s) 8949 with Box F or Box L checked", "(h) Gain or (loss) Subtract column (e) from column (d) and combine the result with column (g)" (2025; created 2025-10-06; sha256 90564c8b)

## 4 — `sd.line4`

- **IRS:** Line 4: zero only after unsupported source screening
- **Encoded (Dollars):** Enter the amount from helper "No amount on an inapplicable line".
- **Refusal:** when sd.other_forms is true, cannot complete Schedule D additional source forms. Prepare the required source forms; their gains/losses are outside the supported securities slice. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"from":"sd.zero","op":"copy"}`
- Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)

## 5 — `sd.line5`

- **IRS:** Line 5: zero only after unsupported source screening
- **Encoded (Dollars):** Enter the amount from helper "No amount on an inapplicable line".
- **Refusal:** when sd.other_forms is true, cannot complete Schedule D additional source forms. Prepare the required source forms; their gains/losses are outside the supported securities slice. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"from":"sd.zero","op":"copy"}`
- Cite: [f1040sd] Schedule D (2025), line 5, "Net short-term gain or (loss) from partnerships, S corporations, estates, and trusts from Schedule(s) K-1" (zero: a Schedule K-1 amount is refused by scope.k1 through scope.schedule1 at Form 1040 line 8) (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.line6_ws`

- **Authored helper label:** Line 8 of the Capital Loss Carryover Worksheet, held as a loss (negative)
- **Encoded (Dollars):** Subtract clcw line 8 from helper "No amount on an inapplicable line".
- Expr: `{"from":"sd.zero","op":"subtract","take":"clcw.line8"}`
- Cite: [f1040sd] p. 1, Part I, line 6, "Short-term capital loss carryover. Enter the amount, if any, from line 8 of your Capital Loss Carryover Worksheet in the instructions" (2025; created 2025-10-06; sha256 90564c8b)

## 6 — `sd.line6`

- **IRS:** Short-term capital loss carryover, from line 8 of the Capital Loss Carryover Worksheet (a loss, negative)
- **Encoded (Dollars):** Choose — [helper "Did line 21 of your 2024 Schedule D show a loss, or would it have, on a correct 2024 return, if you filed none or left a loss off?" = true → helper "Line 8 of the Capital Loss Carryover Worksheet, held as a loss (negative)"] [helper "Did line 21 of your 2024 Schedule D show a loss, or would it have, on a correct 2024 return, if you filed none or left a loss off?" = false → helper "No amount on an inapplicable line"]
- **Refusal:** when sd.other_forms is true, cannot complete Schedule D additional source forms. Prepare the required source forms; their gains/losses are outside the supported securities slice. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"alternatives":[{"guard":{"eq":["sd.carryover",{"const":true}],"op":"test"},"then":"sd.line6_ws"},{"guard":{"eq":["sd.carryover",{"const":false}],"op":"test"},"then":"sd.zero"}],"op":"choose"}`
- Cite: [f1040sd] p. 1, Part I, line 6, "Short-term capital loss carryover. Enter the amount, if any, from line 8 of your Capital Loss Carryover Worksheet in the instructions" (2025; created 2025-10-06; sha256 90564c8b)

## 11 — `sd.line11`

- **IRS:** Line 11: zero only after unsupported source screening
- **Encoded (Dollars):** Enter the amount from helper "No amount on an inapplicable line".
- **Refusal:** when sd.other_forms is true, cannot complete Schedule D additional source forms. Prepare the required source forms; their gains/losses are outside the supported securities slice. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"from":"sd.zero","op":"copy"}`
- Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)

## 12 — `sd.line12`

- **IRS:** Line 12: zero only after unsupported source screening
- **Encoded (Dollars):** Enter the amount from helper "No amount on an inapplicable line".
- **Refusal:** when sd.other_forms is true, cannot complete Schedule D additional source forms. Prepare the required source forms; their gains/losses are outside the supported securities slice. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"from":"sd.zero","op":"copy"}`
- Cite: [f1040sd] Schedule D (2025), line 12, "Net long-term gain or (loss) from partnerships, S corporations, estates, and trusts from Schedule(s) K-1" (zero: a Schedule K-1 amount is refused by scope.k1 through scope.schedule1 at Form 1040 line 8) (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.line14_ws`

- **Authored helper label:** Line 13 of the Capital Loss Carryover Worksheet, held as a loss (negative)
- **Encoded (Dollars):** Subtract clcw line 13 from helper "No amount on an inapplicable line".
- Expr: `{"from":"sd.zero","op":"subtract","take":"clcw.line13"}`
- Cite: [f1040sd] p. 1, Part II, line 14, "Long-term capital loss carryover. Enter the amount, if any, from line 13 of your Capital Loss Carryover Worksheet in the instructions" (2025; created 2025-10-06; sha256 90564c8b)

## 14 — `sd.line14`

- **IRS:** Long-term capital loss carryover, from line 13 of the Capital Loss Carryover Worksheet (a loss, negative)
- **Encoded (Dollars):** Choose — [helper "Did line 21 of your 2024 Schedule D show a loss, or would it have, on a correct 2024 return, if you filed none or left a loss off?" = true → helper "Line 13 of the Capital Loss Carryover Worksheet, held as a loss (negative)"] [helper "Did line 21 of your 2024 Schedule D show a loss, or would it have, on a correct 2024 return, if you filed none or left a loss off?" = false → helper "No amount on an inapplicable line"]
- **Refusal:** when sd.other_forms is true, cannot complete Schedule D additional source forms. Prepare the required source forms; their gains/losses are outside the supported securities slice. Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)
- Expr: `{"alternatives":[{"guard":{"eq":["sd.carryover",{"const":true}],"op":"test"},"then":"sd.line14_ws"},{"guard":{"eq":["sd.carryover",{"const":false}],"op":"test"},"then":"sd.zero"}],"op":"choose"}`
- Cite: [f1040sd] p. 1, Part II, line 14, "Long-term capital loss carryover. Enter the amount, if any, from line 13 of your Capital Loss Carryover Worksheet in the instructions" (2025; created 2025-10-06; sha256 90564c8b)

## 13 — `sd.line13`

- **IRS:** Capital gain distributions
- **Encoded (NonNegDollars):** Add helper "Capital gain distributions, generally Form 1099-DIV box 2a, when you or your spouse received dividends or other distributions; zero otherwise" and div helper "Zero only after distribution scope checks".
- Expr: `{"of":["sd.distributions_if_dividends","div.screen"],"op":"sum"}`
- Cite: [f1040sd] p. 1, Part II, line 13, "Capital gain distributions. See the instructions" (2025; created 2025-10-06; sha256 90564c8b)

## 7 — `sd.line7`

- **IRS:** Combine the amounts for Schedule D line 7
- **Encoded (Dollars):** Add line 1a(h), line 1b(h), line 2(h), line 3(h), line 4, line 5, and line 6.
- Expr: `{"of":["sd.line1a.h","sd.line1b.h","sd.line2.h","sd.line3.h","sd.line4","sd.line5","sd.line6"],"op":"sum"}`
- Cite: [f1040sd] p. 1, Part I, line 7, "Net short-term capital gain or (loss). Combine lines 1a through 6 in column (h)" (2025; created 2025-10-06; sha256 90564c8b)

## 15 — `sd.line15`

- **IRS:** Combine the amounts for Schedule D line 15
- **Encoded (Dollars):** Add line 8a(h), line 8b(h), line 9(h), line 10(h), line 11, line 12, line 13, and line 14.
- Expr: `{"of":["sd.line8a.h","sd.line8b.h","sd.line9.h","sd.line10.h","sd.line11","sd.line12","sd.line13","sd.line14"],"op":"sum"}`
- Cite: [f1040sd] p. 1, Part II, line 15, "Net long-term capital gain or (loss). Combine lines 8a through 14 in column (h)" (2025; created 2025-10-06; sha256 90564c8b)

## 16 — `sd.line16`

- **IRS:** Combine the amounts for Schedule D line 16
- **Encoded (Dollars):** Add line 7 and line 15.
- Expr: `{"of":["sd.line7","sd.line15"],"op":"sum"}`
- Cite: [f1040sd] p. 2, Part III, line 16, "Combine lines 7 and 15 and enter the result" (2025; created 2025-10-06; sha256 90564c8b)

## 17 — `sd.line17`

- **IRS:** Are lines 15 and 16 both gains?
- **Encoded (Bool):** line 15 > $0 and line 16 > $0
- Expr: `{"all":[{"gt":["sd.line15",{"const":0}],"op":"test"},{"gt":["sd.line16",{"const":0}],"op":"test"}],"op":"test"}`
- Cite: [f1040sd] p. 2, Part III, line 17, "Are lines 15 and 16 both gains?" (2025; created 2025-10-06; sha256 90564c8b)

## 20 — `sd.line20`

- **IRS:** Are lines 18 and 19 zero and are you not filing Form 4952?
- **Encoded (Bool):** helper "Line 18. 28% Rate Gain Worksheet result, or zero when line 17 is No (lines 18 through 21 skipped)" = $0 and helper "Line 19. Unrecaptured Section 1250 Gain Worksheet result, or zero when line 17 is No (lines 18 through 21 skipped)" = $0 and helper "Are you filing Form 4952?" = false
- Expr: `{"all":[{"eq":["sd.line18",{"const":0}],"op":"test"},{"eq":["sd.line19",{"const":0}],"op":"test"},{"eq":["sd.filing4952",{"const":false}],"op":"test"}],"op":"test"}`
- Cite: [f1040sd] p. 2, Part III, line 20, "Are lines 18 and 19 both zero or blank and you are not filing Form 4952?" (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.loss_limit`

- **Authored helper label:** Signed annual capital loss limit
- **Encoded (Dollars):** Enter single -$3,000; mfj -$3,000; mfs -$1,500; hoh -$3,000; qss -$3,000 (sd.loss_limit).
- Expr: `{"op":"param","ref":"sd.loss_limit"}`
- Cite: [f1040sd] Schedule D (2025), Parts I–III (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.limited_loss`

- **Authored helper label:** Loss limited to the annual deduction
- **Encoded (Dollars):** Enter the larger of line 16 or helper "Signed annual capital loss limit".
- Expr: `{"of":["sd.line16","sd.loss_limit"],"op":"larger_of"}`
- Cite: [f1040sd] p. 2, Part III, line 21, "If line 16 is a loss, enter here and on Form 1040, 1040-SR, or 1040-NR, line 7a, the smaller of", "The loss on line 16", "($3,000), or if married filing separately, ($1,500)", "treat both amounts as positive numbers" (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.has_loss`

- **Authored helper label:** Line 16 is a loss
- **Encoded (Bool):** line 16 < $0
- Expr: `{"lt":["sd.line16",{"const":0}],"op":"test"}`
- Cite: [f1040sd] p. 2, Part III, line 16, "If line 16 is a loss, skip lines 17 through 20 below. Then, go to line 21" (2025; created 2025-10-06; sha256 90564c8b)

## 21 — `sd.line21`

- **IRS:** Deductible loss, signed; zero when line 21 is skipped
- **Encoded (Dollars):** Choose — [helper "Line 16 is a loss" = true → helper "Loss limited to the annual deduction"] [helper "Line 16 is a loss" = false → helper "No amount on an inapplicable line"]
- Expr: `{"alternatives":[{"guard":{"eq":["sd.has_loss",{"const":true}],"op":"test"},"then":"sd.limited_loss"},{"guard":{"eq":["sd.has_loss",{"const":false}],"op":"test"},"then":"sd.zero"}],"op":"choose"}`
- Cite: [f1040sd] p. 2, Part III, line 21, "If line 16 is a loss, enter here and on Form 1040, 1040-SR, or 1040-NR, line 7a, the smaller of", "The loss on line 16", "($3,000), or if married filing separately, ($1,500)", "If line 16 is a loss, skip lines 17 through 20 below. Then, go to line 21" (2025; created 2025-10-06; sha256 90564c8b)

## 22 — `sd.line22`

- **IRS:** Do you have qualified dividends?
- **Encoded (Bool):** f1040 helper "Qualified dividends (Form 1040 line 3a), when ordinary dividends (box 1a) are above zero; zero otherwise" > $0
- Expr: `{"gt":["f1040.line3a_if_ordinary",{"const":0}],"op":"test"}`
- Cite: [f1040sd] p. 2, Part III, line 22, "Do you have qualified dividends on Form 1040, 1040-SR, or 1040-NR, line 3a?" (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.to1040`

- **Authored helper label:** Capital gain or limited capital loss for Form 1040 line 7a
- **Encoded (Dollars):** Choose — [helper "Line 16 is a loss" = true → line 21] [helper "Line 16 is a loss" = false → line 16]
- Expr: `{"alternatives":[{"guard":{"eq":["sd.has_loss",{"const":true}],"op":"test"},"then":"sd.line21"},{"guard":{"eq":["sd.has_loss",{"const":false}],"op":"test"},"then":"sd.line16"}],"op":"choose"}`
- Cite: [f1040sd] p. 2, Part III, lines 16 and 21, "If line 16 is a gain, enter the amount from line 16 on Form 1040, 1040-SR, or 1040-NR, line 7a", "If line 16 is zero, skip lines 17 through 21 below and enter -0- on Form 1040, 1040-SR, or 1040-NR, line 7a", "If line 16 is a loss, enter here and on Form 1040, 1040-SR, or 1040-NR, line 7a, the smaller of" (2025; created 2025-10-06; sha256 90564c8b)

## (helper) — `sd.net_gain_raw`

- **Authored helper label:** Smaller of Schedule D lines 15 and 16
- **Encoded (Dollars):** Enter the smaller of line 15 or line 16.
- Expr: `{"of":["sd.line15","sd.line16"],"op":"smaller_of"}`
- Cite: [i1040gi] i1040gi p. 38, Qualified Dividends and Capital Gain Tax Worksheet, line 3, "Yes. Enter the smaller of line 15 or line 16 of Schedule D" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `sd.net_gain`

- **Authored helper label:** Nonnegative net capital gain for QDCGT
- **Encoded (NonNegDollars):** Subtract $0 from helper "Smaller of Schedule D lines 15 and 16". If zero or less, enter -0-.
- Expr: `{"from":"sd.net_gain_raw","op":"subtract_floor0","take":{"const":0}}`
- Cite: [i1040gi] i1040gi p. 38, Qualified Dividends and Capital Gain Tax Worksheet, line 3, "Yes. Enter the smaller of line 15 or line 16 of Schedule D. If either line 15 or line 16 is blank or a loss, enter -0-" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `sd.distributions_if_dividends`

- **Authored helper label:** Capital gain distributions, generally Form 1099-DIV box 2a, when you or your spouse received dividends or other distributions; zero otherwise
- **Encoded (NonNegDollars):** Choose — [div helper "In 2025, did you (or, on a joint return, your spouse) own shares of a company or a fund outside a retirement account, or get a Form 1099-DIV?" = true → helper "Capital gain distributions, generally Form 1099-DIV box 2a"] [div helper "In 2025, did you (or, on a joint return, your spouse) own shares of a company or a fund outside a retirement account, or get a Form 1099-DIV?" = false → div helper "No amount in a box whose condition does not hold"]
- Expr: `{"alternatives":[{"guard":{"eq":["div.any",{"const":true}],"op":"test"},"then":"sd.distributions"},{"guard":{"eq":["div.any",{"const":false}],"op":"test"},"then":"div.zero"}],"op":"choose"}`
- Cite: [f1099div] p. 5, Instructions for Recipient, "Box 2a. Shows total capital gain distributions from a regulated investment company (RIC) or real estate investment trust (REIT)" (January 2024 (continuous-use form); sha256 4ea1de80)
