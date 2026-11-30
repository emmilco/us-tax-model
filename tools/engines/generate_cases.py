#!/usr/bin/env python3
"""Generate random returns inside the supported scope: single and head of household returns, then
married filing jointly returns built on the same draws with a spouse added.

Deterministic for a given seed. Every amount is integer cents. The economic
facts an external engine needs (net gains, totals) are derived here from the
same raw facts the project receives, independently of the project's own
Form 8949 and Schedule D logic.

Output: a JSON array of { id, inputs, facts, features } where `inputs` is the
project's interview input map, `facts` the engine-facing economic summary and
`features` the flags the comparison uses for exclusion rules.
"""
import argparse, json, random, re, sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from taxyear import Y  # noqa: E402

TAXPAYER = "person[taxpayer]"
HSA = f"{TAXPAYER}.f8889[hsa]"

PARAMS = json.load(open(ROOT / "canonical" / Y / "params.json"))["params"]["values"]
ENUMS = json.load(open(ROOT / "canonical" / Y / "params.json"))["params"].get("enums") or {}
WAGE_BASE = PARAMS["ss.base"]["value"]  # Social Security wage base, cents
# The year's HSA contribution limits (Form 8889 line 3, self-only and family) and the age-55 addition,
# the IRA contribution limit, and the prior year's standard deduction for a single filer (the
# smallest deduction a prior-year return can show), all in cents.
HSA_SELF_ONLY, HSA_FAMILY, HSA_ADDITIONAL = (PARAMS[k]["value"] for k in ("hsa.self_only", "hsa.family", "hsa.additional"))
IRA_LIMIT = PARAMS["ira.limit"]["value"]
PRIOR_STANDARD_SINGLE = PARAMS["refund.std_single"]["value"]
# The tax year whose definitions this generator is written for (engine/src/generate.ts, GENERATOR_YEAR): every input it
# sets must be declared there, and an undeclared one is an error at evaluation. For another year fit_to_year fits the
# cases to that year's build.
GENERATOR_YEAR = 2025


@lru_cache(maxsize=None)
def declared_inputs():
    """{input line id: its type} over the year's build (canonical/<year>/)."""
    out = {}
    for path in sorted((ROOT / "canonical" / Y).glob("*.json")):
        doc = json.loads(path.read_text())
        form = doc.get("form") if isinstance(doc, dict) else None
        for line in (form or {}).get("lines") or []:
            if (line.get("expr") or {}).get("op") == "input":
                out[line["id"]] = line.get("type", "")
    return out


def declared(line_id):
    """Whether the year's build declares the input `line_id`; always in GENERATOR_YEAR, whose build the generator is
    written for (an undeclared input there is the evaluator's error, not skipped)."""
    return int(Y) == GENERATOR_YEAR or line_id in declared_inputs()


def input_line_id(key):
    """The line id an input key answers: `person[taxpayer].f8889[hsa].x` answers `f8889.x`; a root key itself."""
    m = re.search(r"([a-z0-9_]+)\[[^\]]*\]\.([^.\[\]]+)$", key)
    return f"{m.group(1)}.{m.group(2)}" if m else key


def fit_to_year(inputs):
    """For a year other than GENERATOR_YEAR, the inputs fitted to the year's build, as engine/src/generate.ts's
    dropUndeclared does: an answer to an input the year does not declare (one a later year's operations remove, such
    as Form 5695's Part I and II answers in 2026; tools/year_shared_refs.py lists them) is removed, and an enumerated
    answer the year's enumeration no longer lists becomes its first value. Roster keys (`$...`) are kept. In
    GENERATOR_YEAR the inputs are left as they are."""
    if int(Y) == GENERATOR_YEAR:
        return
    types, enums = declared_inputs(), {k: v.get("values", []) for k, v in ENUMS.items()}
    for key in list(inputs):
        if key.startswith("$"):
            continue
        t = types.get(input_line_id(key))
        if t is None:
            del inputs[key]
            continue
        values = enums.get(t[5:-1]) if t.startswith("Enum(") else None
        if values and isinstance(inputs[key], str) and inputs[key] not in values:
            inputs[key] = values[0]


SS_RATE = (62, 1000)
MEDICARE_RATE = (145, 10000)
ADDL_MEDICARE_RATE = (9, 1000)
ADDL_MEDICARE_START = 20_000_000


def half_up(n, d):
    return (2 * n + d) // (2 * d)


def rate(amount, r):
    return half_up(amount * r[0], r[1])


def log_uniform(rng, lo, hi):
    import math
    return int(round(math.exp(rng.uniform(math.log(lo), math.log(hi)))))


def saver_answers(person):
    """Form 8880: no retirement contributions or distributions in other years, and no screen fired."""
    return {f"{person}.sav_born": True, f"{person}.sav_student": False, f"{person}.sav_claimed": False, f"{person}.sav_trad": False,
            f"{person}.sav_able": False, f"{person}.sav_roth": 0, f"{person}.sav_excess": False, f"{person}.sav_voluntary": 0,
            f"{person}.sav_prior_joint": 0, f"{person}.sav_prior_other": 0,
            # The IRA deduction (Schedule 1 line 20, Form 8606): no traditional IRA contribution, so none of these is reached.
            f"{person}.ira_trad": 0, f"{person}.ira_excess": False, f"{person}.ira_age50": False, f"{person}.ira_work_plan": False,
            f"{person}.ira_basis": 0, f"{person}.ira_basis_adjusted": False, f"{person}.ira_dist": False}


def gen_case(rng, i):
    inputs = {
        "f1040.status": "single", "$person": ["taxpayer"], "person[taxpayer].role": "taxpayer", "person[taxpayer].rrta": False,
        "sb.nominee": False, "sb.bonds_any": False, "sb.bond_special": False, "sb.form5471": False, "sb.line7a": False, "sb.fbar_required": False, "sb.form8938": False, "sb.line8": False, "sb.trust_owner": False,
        "sb.account_any": False, "sb.asset_any": False, "sb.trust_any": False, "sb.company_any": False, "sb.territory_any": False,
        "div.other_boxes": False, "div.box2c": 0, "div.box3": 0,
        "div.box9": 0, "div.box10": 0, "div.box13": 0, "div.basis_reconciled": True,
        "sd.other_forms": False, "sd.carryover": False,
        "qbi.unsupported": False,
        "qbi.carryforward": 0, "qbi.unreported_loss": False,
        "f5695.part1_any": False, "f5695.part2_any": False,
        # Schedule 1 line 8 and line 24a: no other income, no gambling (so no losses) and no jury duty pay.
        "s1.line8_other": False, "s1.gambling_winnings": 0, "s1.gambling_pro": False, "s1.line8g": 0, "s1.line8h": 0,
        "s1.line8i": 0, "s1.line8j": 0, "s1.line8r": 0, "$oi8z": [], "s1.jury_to_employer": 0, "sa.gambling_losses": 0,
        "$sc@person[taxpayer]": [],
        "f4952.line4g": 0, "f4952.carryover": False, "f4952.unsupported": False, "f4952.alternative_allocation": False,
        "f8959.unsupported": False, "f8960.unsupported": False, "f8960.refund": False, "f8960.allocated_taxes": 0,
        "ftc.all_passive": True, "ftc.statements": True, "ftc.eligible": True,
        "$f1095a": [], "s3.line10": 0,
        "sa.sales_tax_wish": False, "sa.estate_tax_income": False, "sa.bond_premium": False, "sa.debt_instrument_loss": False, "sa.pension_unrecovered": False, "sa.impairment_work": False, "sa.gst_paid": False, "sa.foreign_tax_noncreditable": False, "sa.charity_limited": False, "sa.excluded_income": False, "sa.dependent": False,
        "sa.spouse_extra": False, "person[taxpayer].age65": False, "person[taxpayer].blind": False, "sa.spouse_itemizes": False, "sa.elect_itemize": False,
        "sa.personal_property_tax_any": False, "sa.line5c": 0, "sa.gift_carryover": False,
        "scope.schedule1": False, "scope.other_income": False,
        # The credit questions asked of everyone: none of the situations applies.
        "s3.adoption_any": False, "s3.credit_bond": False, "s3.disability_retired": False, "s3.elderly_credit": False, "s3.ev": False,
        "s3.farmland": False, "s3.foreign_any": False, "s3.kerosene": False, "s3.mcc": False, "s3.prior_other_forms": False, "s3.repaid_income": False,
        "refund.any": False,
        # Schedule 1 lines 2a, 8c and 19a: no alimony and no canceled debt.
        "s1.alimony": False, "s1.cod_any": False, "s1.cod_amount": 0,
        "scope.other_line16": False, "s2.amt": False, "s2.other": False,
        "f1040.line25b": 0, "f1040.line25c_other": 0, "f1040.line26": 0, "f1040.line35a": 0, "f1040.line36": 0,
        # Earned income credit questions: an adult aged 25 to 64 living in the United States who is
        # nobody's qualifying child, with no tax-exempt interest.
        "f1040.tax_exempt_any": False, "f1040.tax_exempt_interest": 0, "div.box12": 0, "eic.lived_with_relative": False, "eic.qc_of_another": False, "person[taxpayer].eic_age25": True, "person[taxpayer].eic_under65": True, "eic.us_home": True, "household.married": False,
        "household.credit_disallowed": False, "household.community_property": False, "household.rdp": False, "household.spouse_died_this_year": False, "household.cp_married": False, "eic.died_this_year": False,
        "person[taxpayer].eic_ssn": True, "person[taxpayer].under16": False,
        "$retirement@person[taxpayer]": [],
        # Form 2441: no care expenses and no dependent care benefits.
        "f2441.care": False, "f2441.benefits": False, "f2441.employer_care": False,
    }
    inputs.update(saver_answers(TAXPAYER))
    inputs.update({"ira.special": False, "ira.se_capital": False, "ira.deduct_less": False})
    facts = {}
    features = set()

    # Wages: one or two employers; sometimes high enough for excess Social Security
    # withholding, Additional Medicare Tax and the net investment income tax.
    n_emp = 1 if rng.random() < 0.5 else 2
    tier = rng.random()
    hi = 40_000_000 if tier < 0.15 else (25_000_000 if tier < 0.4 else 15_000_000)
    employers, wages, withheld, ss_withheld, medicare_wages = [], 0, 0, 0, 0
    for k in range(n_emp):
        w = log_uniform(rng, 500_000, hi)
        box3 = min(w, WAGE_BASE)
        e = {"box1": w, "box2": rate(w, (rng.randint(8, 25), 100)), "box3": box3, "box4": rate(box3, SS_RATE),
             "box5": w, "box6": rate(w, MEDICARE_RATE) + (rate(w - ADDL_MEDICARE_START, ADDL_MEDICARE_RATE) if w > ADDL_MEDICARE_START else 0),
             "box7": 0}
        employers.append(e); wages += w; withheld += e["box2"]; ss_withheld += e["box4"]; medicare_wages += w
    inputs["$w2@person[taxpayer]"] = [f"emp_{chr(97 + k)}" for k in range(n_emp)]
    for k, e in enumerate(employers):
        for box, v in e.items():
            inputs[f"person[taxpayer].w2[emp_{chr(97 + k)}].{box}"] = v
        inputs[f"person[taxpayer].w2[emp_{chr(97 + k)}].box12_any"] = False
    facts.update(wages=wages, withheld=withheld, medicare_wages=medicare_wages)
    if n_emp == 2 and sum(e["box3"] for e in employers) > WAGE_BASE:
        features.add("excess_social_security")

    # Interest
    n_int = rng.choice([0, 1, 1, 2])
    inputs["$interest"] = [f"bank_{chr(97 + k)}" for k in range(n_int)]
    interest = 0
    for k in range(n_int):
        a = log_uniform(rng, 1_000, 5_000_000); inputs[f"interest[bank_{chr(97 + k)}].amount"] = a; interest += a
        inputs[f"interest[bank_{chr(97 + k)}].penalty"] = 0
    facts["interest"] = interest

    # Dividends: ordinary includes qualified; section 199A dividends are a separate subset.
    ordinary = 0 if rng.random() < 0.4 else log_uniform(rng, 1_000, 8_000_000)
    qualified = rate(ordinary, (rng.randint(0, 100), 100)) if ordinary else 0
    qbi_div = rate(ordinary, (rng.randint(0, 20), 100)) if ordinary and rng.random() < 0.3 else 0
    inputs["sb.ordinary_dividends"] = ordinary; inputs["f1040.line3a"] = qualified; inputs["qbi.dividends"] = qbi_div
    facts.update(ordinary_dividends=ordinary, qualified_dividends=qualified, section_199a_dividends=qbi_div)
    if qbi_div: features.add("qbi_dividends")
    distributions = 0 if rng.random() < 0.5 else log_uniform(rng, 1_000, 2_000_000)
    inputs["sd.distributions"] = distributions; facts["capital_gain_distributions"] = distributions
    # Special-rate gains reported on Form 1099-DIV (boxes 2b and 2d) select the Schedule D Tax Worksheet.
    box2b = box2d = 0
    if distributions and rng.random() < 0.15:
        box2b = rate(distributions, (rng.randint(0, 50), 100)); features.add("special_gains")
    if distributions and rng.random() < 0.1:
        box2d = rate(distributions - box2b, (rng.randint(0, 50), 100)); features.add("special_gains")
    inputs["div.box2b"] = box2b; inputs["div.box2d"] = box2d
    facts.update(unrecaptured_1250=box2b, gain_28pct=box2d)

    # Sales: Form 8949 boxes A/B (short) and D/E (long), detail route, code none or W.
    n_sales = rng.choice([0, 0, 1, 2, 3])
    inputs["$sales"] = [f"s{k + 1}" for k in range(n_sales)]
    st_gain = lt_gain = 0
    for k in range(n_sales):
        key = f"sales[s{k + 1}]"
        box = rng.choice(["A", "B", "D", "E"])
        proceeds = log_uniform(rng, 100_000, 10_000_000)
        basis = int(proceeds * rng.uniform(0.5, 1.5))
        code = "none"; wash = 0
        if proceeds < basis and rng.random() < 0.25:
            code = "W"; wash = rng.randint(1, basis - proceeds); features.add("wash_sale")
        inputs.update({f"{key}.box": box, f"{key}.route": "detail", f"{key}.code": code,
                       f"{key}.aggregate_eligible": False, f"{key}.proceeds": proceeds,
                       f"{key}.reported_basis": basis, f"{key}.correct_basis": basis, f"{key}.wash_loss": wash})
        gain = proceeds - basis + wash
        if box in ("A", "B"): st_gain += gain
        else: lt_gain += gain
    facts.update(short_term_gain=st_gain, long_term_gain=lt_gain)
    if n_sales:
        features.add("sales")
        inputs["sd.special_any"] = False

    # Itemized deductions, offered on about half the cases. Gifts stay well under the
    # income limits so the project's limitation screen does not fire.
    itemize = rng.random() < 0.5
    medical = log_uniform(rng, 10_000, 3_000_000) if itemize and rng.random() < 0.5 else 0
    salt_income = min(log_uniform(rng, 50_000, 6_000_000), wages // 10) if itemize else 0
    salt_re = log_uniform(rng, 50_000, 2_000_000) if itemize and rng.random() < 0.6 else 0
    mortgage = log_uniform(rng, 100_000, 4_000_000) if itemize and rng.random() < 0.6 else 0
    cash_gifts = min(log_uniform(rng, 10_000, 2_000_000), wages // 8) if itemize and rng.random() < 0.6 else 0
    noncash = min(log_uniform(rng, 10_000, 500_000), wages // 20) if itemize and rng.random() < 0.3 else 0
    inv_interest = log_uniform(rng, 10_000, 1_000_000) if itemize and rng.random() < 0.3 else 0
    inputs.update({"sa.medical_any": bool(medical), "sa.medical_premiums": False, "sa.line1": medical,
                   "sa.state_tax_any": bool(salt_income), "sa.state_tax_other_any": False, "sa.line5a": salt_income,
                   "sa.home_owner": bool(salt_re or mortgage), "sa.home_other": False, "sa.line5b": salt_re, "sa.property_tax_other_any": False, "sa.mortgage_interest": mortgage,
                   "sa.line11": cash_gifts, "f4952.line1": inv_interest,
                   "sa.gifts": bool(cash_gifts or noncash), "f4952.has_interest": bool(inv_interest)})
    inputs["$gift"] = ["items"] if noncash else []
    if noncash:
        inputs.update({"gift[items].deduction": noncash, "gift[items].public_securities": False, "gift[items].special": False})
    facts.update(medical=medical, salt_income_tax=salt_income, salt_real_estate=salt_re, mortgage_interest=mortgage,
                 cash_gifts=cash_gifts, noncash_gifts=noncash, investment_interest=inv_interest)
    if itemize: features.add("itemized_items")
    if distributions: features.add("capital_gain_distributions")
    if inv_interest: features.add("investment_interest")

    # Dependents: children who qualify in full (citizen, SSN, lived all year, supported),
    # under 17 for the child tax credit or 17-23 full-time students for the credit for
    # other dependents; head of household when a child qualifies, on half of those cases.
    n_children = rng.choice([0, 0, 0, 1, 1, 2, 3])
    ages = [rng.randint(0, 16) if rng.random() < 0.75 else rng.randint(17, 23) for _ in range(n_children)]
    inputs["$dependent"] = [f"child_{k + 1}" for k in range(n_children)]
    for k, age in enumerate(ages):
        key = f"dependent[child_{k + 1}]"
        inputs.update({f"{key}.relationship": "child", f"{key}.age": age, f"{key}.younger": True, f"{key}.student": age >= 17, f"{key}.disabled": False,
                       f"{key}.months": 12, f"{key}.self_support": False, f"{key}.joint_return": False, f"{key}.citizen": True,
                       f"{key}.canada_mexico": False, f"{key}.married": False, f"{key}.tin": True, f"{key}.work_ssn": True,
                       f"{key}.gross_income": 0, f"{key}.supported": True, f"{key}.kidnapped": False, f"{key}.spouse_relative": False, f"{key}.qr_all_year": True, f"{key}.absence_no_return": False, f"{key}.other_claimant": False,
                       f"{key}.divorced_rule": False, f"{key}.multiple_support": False, f"{key}.parent_home_paid": False,
                       f"{key}.us_half": True, f"{key}.eic_ssn": True,
                       f"{key}.lived_all_year": True, f"{key}.ever_married": False, f"{key}.parents_apart": False,
                       f"{key}.own_money": False, f"{key}.self_support_view": "under_half", f"{key}.supported_view": "over_half", f"{key}.citizen_ssn": True})
    hoh = n_children > 0 and rng.random() < 0.5
    inputs["f1040.status"] = "hoh" if hoh else "single"
    # A single filer with children did not pay over half the cost of keeping up the home (otherwise head of household
    # fits, and the project refuses single).
    inputs.update({"person[taxpayer].tin": True, "person[taxpayer].work_ssn": True,
                   "household.home_cost": hoh or not n_children, "household.unmarried": True, "s8812.combat_pay": False, "s8812.puerto_rico": False})
    # Every generated child is a qualifying child for the EIC (under 19, or a full-time student under 24,
    # living with the filer in the United States all year, with an SSN).
    facts.update(children=ages, n24=sum(1 for a in ages if a < 17), hoh=hoh, eic_children=min(3, n_children))
    if n_children:
        features.add("dependents")
    if any(a >= 17 for a in ages):
        features.add("other_dependents")
    if hoh:
        features.add("head_of_household")
    if facts["n24"] >= 3:
        features.add("three_or_more_children")

    # Social security benefits on a third of returns (Form 1099-R distributions are added by add_early).
    ss = log_uniform(rng, 100_000, 4_500_000) if rng.random() < 0.33 else 0
    inputs.update({"ssb.benefits": ss, "ssb.pub915": False, "ssb.lump_sum": False, "ssb.terror_disability": False})
    facts["ss_benefits"] = ss
    if ss: features.add("social_security")

    # Schedule 1 items. Unemployment compensation and educator expenses on some returns; an HSA with
    # one coverage type all year, so the deduction is the smaller of the contributions and the limit
    # less employer contributions (Form 8889 lines 3, 12 and 13); student loan interest, whose phase-out
    # PolicyEngine-US computes from the interest paid.
    uc = log_uniform(rng, 100_000, 2_500_000) if rng.random() < 0.2 else 0
    inputs.update({"s1.uc_paid": uc, "s1.uc_repaid": 0, "s1.uc_unsupported": False}); facts["unemployment"] = uc
    if uc: features.add("unemployment")
    edu = rng.randint(1_000, 60_000) if rng.random() < 0.1 else 0
    inputs.update({"person[taxpayer].educator_expenses": edu, "person[taxpayer].eligible_educator": True})
    facts.update(educator_expenses=edu, educator_deduction=min(edu, 30_000))
    if edu: features.add("educator_expenses")
    contrib = employer = hsa_deduction = 0
    if rng.random() < 0.15:
        family = rng.random() < 0.4; age55 = rng.random() < 0.2
        limit = (HSA_FAMILY if family else HSA_SELF_ONLY) + (HSA_ADDITIONAL if age55 else 0)
        employer = rng.randint(0, limit // 2) if rng.random() < 0.5 else 0
        contrib = rng.randint(0, limit - employer)
        hsa_deduction = min(contrib, limit - employer)
        inputs.update({f"{HSA}.coverage_year": "family" if family else "self_only", f"{HSA}.months_eligible": 12,
                       f"{HSA}.months_family": 12 if family else 0, f"{HSA}.age55": age55,
                       f"{HSA}.dec_coverage": "family" if family else "self_only", f"{HSA}.last_month": False})
        features.add("hsa")
    # The Form 8889 questions about the account are answered on every return: the form asks them whenever the account
    # exists, contributions or not, and an unanswered one leaves Schedule 1 and everything after it unknown.
    inputs.update({f"$f8889@{TAXPAYER}": ["hsa"], f"{HSA}.line2": contrib, f"{HSA}.line9": employer, f"{HSA}.line14a": 0,
                   **{f"{HSA}.{k}": False for k in ("owner_died", "inherited_any", "archer", "ira_transfer", "excess_withdrawn",
                                                     "fsa", "spouse_family", "ira_prior", "testing_prior", "dist_code", "mistake_repaid",
                                                     "medical_all", "loan")},
                   f"{HSA}.clear_all_year": True}); facts["hsa_deduction"] = hsa_deduction
    sli = rng.randint(1_000, 300_000) if rng.random() < 0.15 else 0
    inputs.update({"sli.interest": sli}); facts["student_loan_interest"] = sli
    if sli: features.add("student_loan_interest")

    # Foreign tax within the simple-path limit.
    ftc = rng.randint(100, 30_000) if rng.random() < 0.25 else 0
    inputs["ftc.taxes"] = ftc; facts["foreign_tax"] = ftc
    if ftc: features.add("foreign_tax")

    # Schedule 1-A. A separate generator per case leaves every earlier draw, and so the case ids
    # recorded in engine_investigations.json, unchanged. Seniors are 66 or older (born before
    # January 2, 1961, with no question about a final return); tips, the FLSA overtime premium and
    # car loan interest come from one employer or one new qualifying loan, below the wages.
    r = random.Random(f"s1a:{i}")
    inputs.update({"s1a.tips": False, "s1a.overtime": False, "s1a.carloan": False})
    age = 40
    if r.random() < 0.15:
        age = r.randint(66, 85)
        inputs.update({"person[taxpayer].age65": True, "person[taxpayer].died_before_65": False, "person[taxpayer].eic_under65": False})
        features.add("senior")
    tips = r.randint(10_000, min(4_000_000, wages)) if r.random() < 0.12 else 0
    if tips:
        inputs.update({"s1a.tips": True, "$tipjob@person[taxpayer]": ["t"], "person[taxpayer].tipjob[t].listed": True, "person[taxpayer].tipjob[t].tips": tips})
        features.add("tips")
    overtime = r.randint(10_000, min(2_000_000, wages // 3)) if r.random() < 0.12 and wages >= 30_000 else 0
    if overtime:
        inputs.update({"s1a.overtime": True, "$otjob@person[taxpayer]": ["o"], "person[taxpayer].otjob[o].flsa": True, "person[taxpayer].otjob[o].special_rule": False,
                       "person[taxpayer].otjob[o].method": "premium", "person[taxpayer].otjob[o].statement": overtime})
        features.add("overtime")
    car = r.randint(5_000, 1_500_000) if r.random() < 0.1 else 0
    if car:
        inputs.update({"s1a.carloan": True, "$carloan": ["v"], "carloan[v].kind": "original", "carloan[v].requirements": True,
                       "carloan[v].vehicle": True, "carloan[v].mixed": False, "carloan[v].interest": car})
        features.add("car_loan_interest")
    facts.update(age=age, tips=tips, overtime=overtime, car_loan_interest=car)
    add_form_features(random.Random(f"forms:{i}"), inputs, facts, features, ages, wages, age)
    add_carryovers(random.Random(f"carry:{i}"), inputs, facts, features)
    add_marketplace(random.Random(f"ptc:{i}"), inputs, facts, features)
    add_education(random.Random(f"edu:{i}"), inputs, facts, features, ages, young_ok=i < 100_000)
    early_answers(inputs, TAXPAYER)
    if not facts.get("ira_contribution") and not facts.get("roth_contribution"):
        add_early(random.Random(f"early:{i}"), inputs, facts, features, TAXPAYER, "taxpayer")
    return {"id": f"gen-{i:05d}", "inputs": inputs, "facts": facts, "features": sorted(features)}


# Form 5329 exceptions drawn for an early traditional IRA distribution (i5329 p. 5; 01 and 06 apply only to plans);
# the limited ones (05, 09, 19, 22, 23) are listed more than once.
EARLY_EXCEPTIONS = ("e09", "e09", "e19", "e19", "e22", "e23", "e05", "e12", "e02", "e03", "e07", "e08", "e21")
UNLIMITED_EXCEPTIONS = ("e12", "e02", "e03", "e07", "e08", "e21")


def early_answers(inputs, person):
    """Form 5329's per-person answers and Form 8889's box 1 answer: none of the parts not prepared, no earlier
    first-home distributions or births, no HSA excess (the generated HSA contributions stay within the limit)."""
    inputs.update({f"{person}.x_other": False, f"{person}.x_prior09": 0, f"{person}.x_births": 0, f"{person}.x_hsa_value": 0})
    for h in inputs.get(f"$f8889@{person}", []):
        H = f"{person}.f8889[{h}]"
        inputs[f"{H}.employer_in_box1"] = False
        # Part VII reads the Form 8889 limit (lines 3 to 8) on every return with the form, so an account with no
        # contributions answers its coverage too: coverage changed during the year, with no eligible months.
        for k, v in (("coverage_year", "changed"), ("months_eligible", 0), ("months_family", 0), ("age55", False), ("dec_coverage", "none"), ("last_month", False)):
            inputs.setdefault(f"{H}.{k}", v)


def add_early(r, inputs, facts, features, person, who):
    """A Form 1099-R for a traditional IRA early distribution on about one return in ten (only where there are no IRA
    or Roth contributions, so Form 8880 is not involved): one entry, sometimes two, code 1 or (about one in five)
    code S, nothing rolled over, so the taxable amount is box 1. About three in ten claim an exception with the amount
    it covers, the limited ones (not beside a code S entry) sometimes over their limits (earlier first-home
    distributions, one or two births or adoptions). Most amounts are multiples of $10, so that 10% is whole dollars; the rest carry cents. The facts
    give each engine the taxable IRA distributions and each entry. A separate generator leaves every earlier draw
    unchanged."""
    if r.random() >= 0.1:
        return
    n = 2 if r.random() < 0.3 else 1
    keys = [f"ira_{k + 1}" for k in range(n)]
    inputs[f"$retirement@{person}"] = keys
    entries, first = [], None
    codes = ["simple_S" if r.random() < 0.2 else "early_1" for _ in keys]
    # With a code S distribution, a limited exception over its limit is refused (x_limit_binds), so it is not drawn.
    choices = EARLY_EXCEPTIONS if "simple_S" not in codes else UNLIMITED_EXCEPTIONS
    for k, code in zip(keys, codes):
        E = f"{person}.retirement[{k}]"
        box1 = r.randint(50, 3_000) * 1_000 if r.random() < 0.75 else r.randint(50_000, 3_000_000)
        exc, amount = "none", 0
        if r.random() < 0.3:
            exc = first if first is not None and r.random() < 0.5 else r.choice(choices)
            first = exc
            amount = {"e09": lambda: r.randint(200_000, 1_200_000), "e19": lambda: r.randint(100_000, 900_000),
                      "e22": lambda: r.randint(200_000, 1_400_000), "e23": lambda: r.randint(20_000, 200_000)}.get(
                exc, lambda: box1 if r.random() < 0.6 else r.randint(0, box1))()
            if exc == "e09" and r.random() < 0.4:
                inputs[f"{person}.x_prior09"] = r.randint(1, 1_000_000)
            if exc == "e19":
                inputs[f"{person}.x_births"] = 1 if r.random() < 0.8 else 2
        inputs.update({f"{E}.account": "traditional_ira", f"{E}.code": code, f"{E}.box1": box1, f"{E}.box5": 0, f"{E}.rollover": 0,
                       f"{E}.special": False, f"{E}.annuity": False, f"{E}.cost": 0, f"{E}.used_last_year": False, f"{E}.last_line4": 0,
                       f"{E}.joint_life": False, f"{E}.age": 40, f"{E}.combined_age": 80, f"{E}.months": 12, f"{E}.recovered": 0,
                       f"{E}.sav_military": False, f"{E}.sav_404k": False, f"{E}.sav_inherited": False,
                       f"{E}.early_screen": False, f"{E}.code_screen": False, f"{E}.exception": exc, f"{E}.exc_amount": amount})
        entries.append({"who": who, "code": code, "taxable": box1, "exception": exc, "exc_amount": amount})
    facts.setdefault("early", []).extend(entries)
    facts["ira_distributions" if who == "taxpayer" else "spouse_ira_distributions"] = sum(e["taxable"] for e in entries)
    features.update({"ira_distribution", "early_distribution"})
    if any(e["exception"] != "none" for e in entries):
        features.add("early_exception")
    if any(e["code"] == "simple_S" for e in entries):
        features.add("early_simple")
    if who == "spouse":
        features.add("early_spouse")


EDU_ANSWERS = ("", "_1098t", "_over", "_line23", "_line24", "_line25", "_line26", "_ein")
EDU_AMOUNTS = ("_inst", "_mat", "_a_this_year", "_a_next_year", "_refunds")


def edu_entry_defaults(inputs, entry):
    """A person or dependent entry with no education expenses: every Form 8863 answer No, every amount zero."""
    inputs.update({f"{entry}.edu{k}": False for k in EDU_ANSWERS})
    inputs.update({f"{entry}.edu{k}": 0 for k in EDU_AMOUNTS})


def edu_line7_answers(inputs, person, age, r=None):
    """Form 8863 line 7 birth-date, student, support and parent answers for a filer `age` at the end of the year (born
    before January 2, 2007 means 19 or older, before January 2, 2002 means 24 or older)."""
    young = r is not None
    inputs.update({f"{person}.edu_over18": age >= 19, f"{person}.edu_age24": age >= 24,
                   f"{person}.edu_fulltime": young and r.random() < 0.6, f"{person}.edu_half_support": young and r.random() < 0.6,
                   f"{person}.edu_parent": not young or r.random() < 0.9})


def edu_student(r, inputs, entry):
    """One student's Form 8863 inputs: about three in four pass Part III lines 23 to 26 with the institution's EIN (an AOC
    student); the rest have had the credit for 4 earlier years, have no EIN (the line 31 fallback), completed the first 4
    years or were not enrolled half-time (an LLC student). Amounts are usually multiples of $20. Returns the student's
    economic facts, figured from the raw amounts by the credit rules (i8863 pp. 4-6), not from the project's lines."""
    whole = r.random() < 0.75
    amount = lambda lo, hi: r.randint(lo // 2000, hi // 2000) * 2000 if whole else r.randint(lo, hi)
    inst = amount(50_000, 1_500_000)
    mat = amount(2_000, 150_000) if r.random() < 0.5 else 0
    a2025 = amount(0, inst // 2) if r.random() < 0.3 else 0
    a2026 = amount(0, 40_000) if r.random() < 0.05 else 0
    refunds = amount(0, 40_000) if r.random() < 0.05 else 0
    why = "aoc" if r.random() < 0.75 else r.choice(["line23", "ein", "ein", "line23", "line25", "line24"])
    inputs.update({f"{entry}.edu": True, f"{entry}.edu_1098t": True, f"{entry}.edu_inst": inst, f"{entry}.edu_mat": mat,
                   f"{entry}.edu_a_this_year": a2025, f"{entry}.edu_a_next_year": a2026, f"{entry}.edu_refunds": refunds, f"{entry}.edu_over": False,
                   f"{entry}.edu_line23": why == "line23", f"{entry}.edu_line24": why != "line24", f"{entry}.edu_line25": why == "line25",
                   f"{entry}.edu_line26": False, f"{entry}.edu_ein": why != "ein"})
    assistance = a2025 + a2026 + refunds
    aoc_expenses = max(0, inst + mat - assistance)
    capped = min(aoc_expenses, 400_000)
    aoc = why == "aoc"
    return {"aoc": aoc, "aoc_expenses": aoc_expenses if aoc else 0, "llc_expenses": 0 if aoc else max(0, inst - assistance),
            "credit": (min(capped, 200_000) + rate(max(0, capped - 200_000), (25, 100))) if aoc else 0}


def edu_totals(facts, features):
    """Form 8863 lines 1 and 10 from the students' facts, and the education features."""
    students = facts["education"]["students"]
    facts["education"]["line1"] = sum(s["credit"] for s in students)
    facts["education"]["line10"] = sum(s["llc_expenses"] for s in students)
    features.add("education")
    if any(s["aoc"] for s in students):
        features.add("education_aoc")
    if any(not s["aoc"] for s in students):
        features.add("education_llc")


def add_education(r, inputs, facts, features, ages, young_ok):
    """Form 8863 on about one return in eight: one student, sometimes two, among you and the dependents 17 or older.
    On some single returns with no dependents, no IRA contributions and a filer under 65 the student is you at 18 to
    23, with line 7 answers in both branches. A Form 8862 claim, a ban and an academic period whose assistance exceeds
    its expenses are No; every entry without expenses answers No. A separate generator leaves every earlier draw
    unchanged."""
    inputs.update({"f8863.paid": False, "f8863.ban": False})
    edu_entry_defaults(inputs, TAXPAYER)
    edu_line7_answers(inputs, TAXPAYER, facts.get("age", 40))
    for k in range(len(ages)):
        edu_entry_defaults(inputs, f"dependent[child_{k + 1}]")
    if r.random() >= 0.125:
        return
    pool = ["taxpayer"] + [k for k, a in enumerate(ages) if a >= 17]
    chosen = r.sample(pool, 2 if len(pool) > 1 and r.random() < 0.3 else 1)
    students = []
    for who in chosen:
        entry = TAXPAYER if who == "taxpayer" else f"dependent[child_{who + 1}]"
        students.append({"who": who, **edu_student(r, inputs, entry)})
        if who == "taxpayer" and young_ok and not ages and facts.get("age", 40) == 40 and not facts.get("ira_contribution") \
                and not facts.get("roth_contribution") and r.random() < 0.4:
            # A filer under 24: the earned income credit's age test (born before January 2, 2001) fails, and the
            # saver's credit student answer follows the full-time answer (there are no contributions).
            age = r.randint(18, 23)
            facts["age"] = age
            edu_line7_answers(inputs, TAXPAYER, age, r)
            inputs.update({f"{TAXPAYER}.eic_age25": False, f"{TAXPAYER}.sav_student": inputs[f"{TAXPAYER}.edu_fulltime"]})
            features.add("young_filer")
    inputs["f8863.paid"] = True
    facts["education"] = {"students": students}
    edu_totals(facts, features)


def add_marketplace(r, inputs, facts, features):
    """A Form 1095-A on about one return in twelve: full-year coverage with the same columns A and B every month, and
    advance payments from none to more than the credit. The screens are answered No (the generated families are
    unaffected by them), the 48-state poverty table applies, and claimed dependents are not required to file. A
    separate generator leaves every earlier draw unchanged."""
    inputs.update({"f8962.alloc": False, "f8962.married_this_year": False, "f8962.other": False, "f8962.premium_adjust": False, "f8962.same_state_counted": False, "f8962.alien_below": False,
                   "f8962.fpl_table": "contiguous", "f8962.estimate_100": True})
    for k in inputs.get("$dependent", []):
        inputs.update({f"dependent[{k}].ptc_files": False, f"dependent[{k}].ptc_magi": 0})
    if r.random() >= 0.08:
        return
    a, b = r.randint(20_000, 150_000), r.randint(15_000, 130_000)
    c_total = r.randint(0, 12 * b) if r.random() < 0.8 else 0
    inputs.update({"$f1095a": ["mkt"], "f1095a[mkt].uniform": True, "f1095a[mkt].void": False, "f1095a[mkt].b_counted": True, "f1095a[mkt].mo_a": a,
                   "f1095a[mkt].mo_b": b, "f1095a[mkt].c_total": c_total})
    facts["marketplace"] = {"premium": a, "slcsp": b, "advance": c_total}
    features.add("marketplace")


def carryovers_by_rule(taxable, deduction, st, lt):
    """The carryovers into the next year by Pub. 550's rule (p550 p. 102), not by the worksheet's lines: the
    carryover is the net loss that is more than the lesser of the allowable deduction and taxable income
    increased by it, the short-term loss used first, each kept short- or long-term, a loss of one term first
    reduced by a gain of the other. Returns (short-term, long-term), positive cents."""
    used = min(deduction, max(0, taxable + deduction))
    st_loss, lt_loss, st_gain, lt_gain = max(0, -st), max(0, -lt), max(0, st), max(0, lt)
    return max(0, st_loss - lt_gain - used), max(0, lt_loss - st_gain - max(0, used - st_loss))


def add_carryovers(r, inputs, facts, features):
    """A capital loss carried from 2024 on about one return in seven, from a 2024 Schedule D whose line 16 is a
    loss and 2024 taxable income that is sometimes negative; and, for itemizers with investment interest, a
    Form 4952 carryforward from 2024 on about three in ten. A separate generator leaves every earlier draw
    unchanged."""
    inputs.update({"clcw.spouse_screen": False, "f8960.prior_2i": False})
    carry_st = carry_lt = 0
    if r.random() < 0.15:
        st = -r.randint(1, 3_000_000) if r.random() < 0.6 else r.randint(0, 1_500_000)
        lt = -r.randint(1, 3_000_000) if r.random() < 0.6 else r.randint(0, 1_500_000)
        if st + lt >= 0:
            st = -(lt + r.randint(1, 1_000_000))
        agi = r.randint(-1_000_000, 1_500_000) if r.random() < 0.25 else r.randint(1_500_001, 20_000_000)
        deductions = r.randint(PRIOR_STANDARD_SINGLE, 3_000_000)
        line21 = min(300_000, -(st + lt))
        inputs.update({"sd.carryover": True, "clcw.prior_11": agi, "clcw.prior_14": deductions, "clcw.prior_sd7": st,
                       "clcw.prior_sd15": lt, "clcw.prior_sd21": line21})
        carry_st, carry_lt = carryovers_by_rule(agi - deductions, line21, st, lt)
        facts["prior_year"] = {"line15": agi - deductions, "sd7": st, "sd15": lt, "sd21": line21}
        features.add("capital_loss_carryover")
    facts.update(capital_loss_carryover_st=carry_st, capital_loss_carryover_lt=carry_lt)
    carry_ii = 0
    if facts.get("investment_interest") and r.random() < 0.3:
        carry_ii = r.randint(1_000, 1_000_000)
        inputs.update({"f4952.carryover": True, "f4952.prior_7": carry_ii})
        features.add("investment_interest_carryover")
    facts["investment_interest_carryover"] = carry_ii


def add_form_features(r, inputs, facts, features, ages, wages, age):
    """Form 2441 care expenses, IRA and Roth contributions (the IRA deduction and Form 8880) and
    Form 5695 costs. A separate generator leaves every earlier draw unchanged."""
    # Form 2441: care paid for the children under 13, one provider with a taxpayer identification
    # number, no dependent care benefits. Every dependent answers the care questions once the
    # form is filed; a 13-year-old was not under 13 when care was paid.
    under13 = [k for k, a in enumerate(ages) if a < 13]
    care_paid = {}
    if under13 and r.random() < 0.45:
        for k in under13:
            if r.random() < 0.8:
                care_paid[k] = r.randint(50_000, 900_000)
    if care_paid:
        inputs.update({"f2441.care": True, "f2441.student": False, "f2441.unable": False,
                       "f2441.care_other": False, "f2441.nondependent": False, "f2441.prior_year": False, "f2441.other_care_expenses": 0,
                       "f2441.line13": 0, "f2441.line14": 0, "f2441.plans_differ": False, "f2441.plan_max": 500_000,
                       "$dcprov": ["p0"], "dcprov[p0].tin_kind": "tin", "dcprov[p0].household": False,
                       "dcprov[p0].paid": sum(care_paid.values()), "dcprov[p0].related": False})
        for k in range(len(ages)):
            inputs.update({f"dependent[child_{k + 1}].dc_paid": care_paid.get(k, 0),
                           f"dependent[child_{k + 1}].dc_incapable": False, f"dependent[child_{k + 1}].dc_under13": False})
        features.add("dependent_care")
    facts.update(care_expenses=sum(care_paid.values()), care_persons=len(under13) if care_paid else 0)

    # Traditional IRA contributions within the limit and the wages, sometimes with a Roth
    # contribution (Form 8880 line 1 counts both) and sometimes under an employer plan, which
    # phases the deduction out by modified AGI (IRA Deduction Worksheet). Plan coverage together
    # with social security benefits needs the Pub. 590-A Appendix B worksheets, which the project
    # refuses, so a return with benefits has no plan.
    trad = roth = 0; work_plan = False
    if r.random() < 0.35:
        trad = r.randint(50_000, min(IRA_LIMIT, wages))
        roth = r.randint(0, IRA_LIMIT - trad) if r.random() < 0.3 else 0
        work_plan = r.random() < 0.3 and not facts.get("ss_benefits")
        inputs.update({f"{TAXPAYER}.sav_trad": True, f"{TAXPAYER}.ira_trad": trad, f"{TAXPAYER}.sav_roth": roth,
                       f"{TAXPAYER}.ira_age50": age >= 50, f"{TAXPAYER}.ira_work_plan": work_plan})
        features.add("ira_contribution")
        if work_plan:
            features.add("ira_work_plan")
    facts.update(ira_contribution=trad, roth_contribution=roth, ira_work_plan=work_plan)

    # Form 5695. Part I: solar electric property, sometimes solar water heating and battery storage
    # of at least 3 kWh; no fuel cell, no carryforward. Part II: insulation, exterior doors (each under
    # the $250 per-door cap), windows, central air conditioners, furnaces, home energy audits and
    # heat pumps; no gas water heaters or enabling property, which the engines do not model.
    part1 = {}
    if r.random() < 0.1:
        part1 = {"solar_electric": r.randint(500_000, 4_000_000),
                 "solar_water": r.randint(200_000, 1_000_000) if r.random() < 0.3 else 0,
                 "battery": r.randint(500_000, 2_000_000) if r.random() < 0.3 else 0}
        inputs.update({"f5695.part1_any": True, "f5695.business_use": False, "f5695.construction_later": False,
                       "f5695.line1": part1["solar_electric"], "f5695.line2": part1["solar_water"], "f5695.line3": 0,
                       "f5695.line4": 0, "f5695.line5a": part1["battery"] > 0, "f5695.battery_cost": part1["battery"],
                       "f5695.line7a": False, "f5695.carry_in": 0, "f5695.joint_occupancy": False,
                       "f5695.separate_homes": False, "f5695.condo": False})
        features.add("residential_clean_energy")
    part2 = {}
    if r.random() < 0.12:
        heat_pump = r.randint(300_000, 1_200_000) if r.random() < 0.3 else 0
        others = not heat_pump or r.random() < 0.3
        pick = lambda p, lo, hi: r.randint(lo, hi) if others and r.random() < p else 0
        part2 = {"insulation": pick(0.5, 50_000, 600_000), "door1": pick(0.4, 20_000, 83_000),
                 "door2": pick(0.5, 20_000, 83_000), "windows": pick(0.5, 100_000, 400_000),
                 "central_ac": pick(0.3, 300_000, 800_000), "furnace": pick(0.15, 200_000, 600_000),
                 "audit": pick(0.3, 20_000, 80_000), "heat_pump": heat_pump}
        if part2["door1"] == 0:
            part2["door2"] = 0
        if not any(part2.values()):
            part2["insulation"] = r.randint(50_000, 600_000)
        section_b = any(part2[k] for k in ("central_ac", "furnace", "heat_pump"))
        inputs.update({"f5695.part2_any": True, "f5695.business_use": False, "f5695.joint_occupancy": False,
                       "f5695.separate_homes": False, "f5695.condo": False, "f5695.reconstruct_later": False,
                       "f5695.line17a": True, "f5695.line17b": True, "f5695.line17c": True, "f5695.line17e": False,
                       "f5695.line18a": part2["insulation"], "f5695.line19a": part2["door1"], "f5695.line19d_i": part2["door2"],
                       "f5695.line19d_ii": 0, "f5695.line19e": 0, "f5695.qmid_doors": True,
                       "f5695.line20a_i": part2["windows"], "f5695.line20a_ii": 0, "f5695.line20a_iii": 0, "f5695.line20a_iv": 0,
                       "f5695.line20b": 0, "f5695.qmid_windows": True,
                       "f5695.line21a": section_b, "f5695.line21b": section_b, "f5695.b_new_home": False,
                       "f5695.line22a": part2["central_ac"], "f5695.line22b": 0, "f5695.qmid_ac": True,
                       "f5695.line23a_i": 0, "f5695.line23a_ii": 0, "f5695.line23b": 0, "f5695.qmid_wh": True,
                       "f5695.line24a": part2["furnace"], "f5695.line24b": 0, "f5695.qmid_furnace": True,
                       "f5695.line25a": False, "f5695.line26a": part2["audit"] > 0, "f5695.line26b": part2["audit"],
                       "f5695.line29a": heat_pump, "f5695.line29b": 0, "f5695.line29c": 0, "f5695.line29d": 0,
                       "f5695.line29e": 0, "f5695.line29f": 0, "f5695.qmid_hp": True})
        features.add("home_improvement")
        if part2["furnace"]:
            features.add("furnace")
        if heat_pump and others and any(v for k, v in part2.items() if k != "heat_pump"):
            features.add("heat_pump_with_improvements")
    # A year whose build has no Part I (or Part II) cost lines takes no such costs: the draws above keep the random
    # stream the same, and fit_to_year removes the answers.
    if part1 and not declared("f5695.line1"):
        part1 = {}
        features.discard("residential_clean_energy")
    if part2 and not declared("f5695.line18a"):
        part2 = {}
        features -= {"home_improvement", "furnace", "heat_pump_with_improvements"}
    facts.update(energy_part1=part1, energy_part2=part2)
    # The credits before the tax limit, figured from the costs alone (Form 5695 lines 6b, 28 and 29h).
    pct = lambda c: rate(c, (30, 100))
    part1_credit = pct(sum(part1.values())) if part1 else 0
    part2_credit = 0
    if part2:
        doors = min(min(pct(part2["door1"]), 25_000) + pct(part2["door2"]), 50_000)
        items = (min(pct(part2["insulation"]), 120_000) + doors + min(pct(part2["windows"]), 60_000)
                 + min(pct(part2["central_ac"]), 60_000) + min(pct(part2["furnace"]), 60_000) + min(pct(part2["audit"]), 15_000))
        part2_credit = min(items, 120_000) + min(pct(part2["heat_pump"]), 200_000)
    facts["energy_credit"] = part1_credit + part2_credit


SPOUSE = "person[spouse]"


def make_joint(case, j):
    """A married filing jointly return: the generated return, with a spouse who may have wages
    (one or two employers) and may be 66 or older. A separate generator keeps every single-filer
    case unchanged."""
    r = random.Random(f"mfj:{j}")
    inputs, facts, features = case["inputs"], case["facts"], set(case["features"]) - {"head_of_household"}
    inputs["f1040.status"] = "mfj"; inputs["$person"] = ["taxpayer", "spouse"]
    inputs["household.unmarried"] = False
    inputs["household.married"] = True
    age = r.randint(66, 85) if r.random() < 0.15 else r.randint(25, 64)
    inputs.update({f"{SPOUSE}.role": "spouse", f"{SPOUSE}.rrta": False, f"{SPOUSE}.tin": True, f"{SPOUSE}.work_ssn": True,
                   f"{SPOUSE}.eic_ssn": True, f"{SPOUSE}.under16": False,
                   f"{SPOUSE}.age65": age >= 66, f"{SPOUSE}.blind": False, f"{SPOUSE}.eic_age25": True,
                   f"{SPOUSE}.eic_under65": age < 66, f"{SPOUSE}.educator_expenses": 0,
                   f"$tipjob@{SPOUSE}": [], f"$otjob@{SPOUSE}": [], f"$f8889@{SPOUSE}": [], f"$sc@{SPOUSE}": [],
                   f"$retirement@{SPOUSE}": []})
    inputs.update(saver_answers(SPOUSE))
    if age >= 66:
        inputs[f"{SPOUSE}.died_before_65"] = False; features.add("spouse_senior")
    n_emp = 0 if r.random() < 0.3 else (1 if r.random() < 0.6 else 2)
    keys = [f"emp_{chr(97 + k)}" for k in range(n_emp)]
    inputs[f"$w2@{SPOUSE}"] = keys
    wages = medicare = withheld = 0; box3s = []
    for k in keys:
        w = log_uniform(r, 500_000, 25_000_000)
        box3 = min(w, WAGE_BASE)
        e = {"box1": w, "box2": rate(w, (r.randint(8, 25), 100)), "box3": box3, "box4": rate(box3, SS_RATE), "box5": w,
             "box6": rate(w, MEDICARE_RATE) + (rate(w - ADDL_MEDICARE_START, ADDL_MEDICARE_RATE) if w > ADDL_MEDICARE_START else 0), "box7": 0}
        for box, v in e.items(): inputs[f"{SPOUSE}.w2[{k}].{box}"] = v
        inputs[f"{SPOUSE}.w2[{k}].box12_any"] = False
        wages += w; medicare += w; withheld += e["box2"]; box3s.append(box3)
    if n_emp == 2 and sum(box3s) > WAGE_BASE:
        features.add("excess_social_security")
    # Form 8863: the spouse's entry, a student on about one joint return in sixteen. A separate generator.
    edu_entry_defaults(inputs, SPOUSE)
    edu_line7_answers(inputs, SPOUSE, age)
    redu = random.Random(f"edu-mfj:{j}")
    if redu.random() < 0.0625:
        inputs["f8863.paid"] = True
        facts.setdefault("education", {"students": []})["students"].append({"who": "spouse", **edu_student(redu, inputs, SPOUSE)})
        edu_totals(facts, features)
    early_answers(inputs, SPOUSE)
    if not facts.get("ira_contribution") and not facts.get("roth_contribution"):
        add_early(random.Random(f"early-mfj:{j}"), inputs, facts, features, SPOUSE, "spouse")
    facts.update(joint=True, hoh=False, spouse_age=age, spouse_wages=wages, withheld=facts["withheld"] + withheld,
                 medicare_wages=facts["medicare_wages"] + medicare)
    features.add("joint")
    return {"id": f"mfj-{j:05d}", "inputs": inputs, "facts": facts, "features": sorted(features)}


SC_ZERO = ["line2", "line6", "line8", "line10", "line11", "line14", "line15", "line16a", "interest_other", "line17", "line18", "line19",
           "rent_equipment", "line20b", "line21", "line22", "line23", "line24a", "meals_50", "meals_80", "meals_100", "line25", "line26", "line48",
           "line35", "line36", "line37", "line38", "line39", "line41"]


def make_se(case, j):
    """A return with one Schedule C business for you: gross receipts and one total of expenses (office
    expense), no vehicles, property, home office or retirement plan; sometimes a loss. A separate
    generator keeps every other case unchanged."""
    r = random.Random(f"se:{j}")
    inputs, facts, features = case["inputs"], case["facts"], set(case["features"])
    receipts = log_uniform(r, 100_000, 30_000_000)
    expenses = receipts * r.randint(5, 115) // 100
    pre = "person[taxpayer].sc[biz]"
    inputs["$sc@person[taxpayer]"] = ["biz"]
    for k in SC_ZERO:
        inputs[f"{pre}.{k}"] = 0
    inputs.update({f"{pre}.statutory": False, f"{pre}.passive": True, f"{pre}.spouse_owned": False, f"{pre}.method_other": False,
                   f"{pre}.business_credit": False, f"{pre}.fuel_credit": False, f"{pre}.at_risk_prior": False,
                   f"{pre}.special": False, f"{pre}.ho_uses": False, f"{pre}.at_risk": True, f"{pre}.inventory_other": False,
                   f"{pre}.hi_uses": False, f"{pre}.tips_ot": False, f"{pre}.line1": receipts, f"{pre}.line18": expenses,
                   f"$scveh@{pre}": [], f"$asset@{pre}": [], f"$ltc@{pre}": [],
                   "person[taxpayer].se_screen": False, "person[taxpayer].plan": "none", "s179.line10": 0})
    for loan in inputs.get("$carloan", []):
        inputs[f"carloan[{loan}].col_ii_input"] = 0
    facts["self_employment_income"] = receipts - expenses
    features.add("self_employed")
    return {"id": f"se-{j:05d}", "inputs": inputs, "facts": facts, "features": sorted(features)}


# The amounts div.any gates directly (Form 1099-DIV boxes 1a, 2a, 3, 9, 10, 12 and 13), as in engine/src/generate.ts.
DIV_ANY_GATED = ("sb.ordinary_dividends", "sd.distributions", "div.box3", "div.box9", "div.box10", "div.box12", "div.box13")

# The generator draws a return with working answers that are no longer inputs: screens and birth-date facts that the
# interview now asks as separate questions and derives. redraft_answers turns them into the questions' answers at the
# end, as engine/src/generate.ts does, so that every draw, and so every earlier case, is the one it was.
# Working answers of a person: the birth-date facts (the birth year is figured from the person's age) and the screens.
PERSON_WORKING = ("age65", "eic_under65", "eic_age25", "died_before_65", "sav_born", "under16", "edu_over18", "edu_age24",
                  "ira_age50", "ira_excess", "sav_excess", "x_other")
# The questions person.x_other and person.ira_excess were taken apart into: no generated person has one.
PERSON_NO = ("x_edu_account", "x_edu_taxable", "x_edu_excess", "x_archer_excess", "x_ira_prior_excess", "x_hsa_prior_excess",
             "inherited_account", "rmd_missed", "ira_extra_left", "ira_recharacterized", "born_jan1", "under16_at_year_end",
             "age50_at_year_end", "age55_at_year_end", "died_at_64")
# Screens answered No on every generated return, and the questions each was taken apart into, all answered No (a
# question beneath a parent answered No is not asked; its answer is then not read).
SCREENS_NO = {
    "sd.other_forms": ("sd.sold_other", "sd.business_property", "sd.installment", "sd.like_kind", "sd.casualty", "sd.condemned",
                       "sd.f2439", "sd.sec1256", "sd.small_business_stock", "sd.trader_election", "sd.qof"),
    "qbi.unsupported": ("qbi.coop_patron", "qbi.prior_form", "qbi.reit_loss", "qbi.suspended"),
    "f8959.unsupported": ("f8959.territory_w2",),
    "s1.line8_other": ("s1.inmate_wages", "s1.ltc_payout", "s1.nqdc_pension", "s1.olympic", "s1.stock_options",
                       "s1.winnings_any", "s1.state_disability"),
    "s1.line8g": ("s1.alaska_any",), "s1.line8h": ("s1.jury_any",), "s1.line8i": ("s1.winnings_any",),
    "s1.line8j": ("s1.hobby_any",), "s1.line8r": ("s1.scholarship_any",),
    "s2.amt": ("s2.amt_business", "s2.amt_boat", "s2.options_any", "s2.iso", "s2.iso_vested"),
    "s2.other": ("s2.credit_recapture", "s2.household_help", "s2.household_employee", "s2.hsa_testing", "s2.lookback",
                 "s2.mortgage_subsidy", "s2.other_tax", "s2.w2_marks"),
    "scope.schedule1": ("scope.archer_msa", "scope.armed_forces", "scope.artist_official", "scope.attorney_fees",
                        "scope.business_before", "scope.church_exempt_wages", "scope.clergy", "scope.farm", "scope.k1",
                        "scope.military_move", "scope.nol", "scope.performer_expenses", "scope.recovery", "scope.reforestation",
                        "scope.religious_work", "scope.remic", "scope.rental", "scope.reservist_expenses", "scope.se_plan_other",
                        "scope.trade_act_repaid", "scope.w2_marks"),
    "scope.other_income": ("scope.adoption_benefits", "scope.care_benefits_other", "scope.chapter11", "scope.disaster_distribution", "scope.fiscal_year",
                           "scope.excess_deferral", "scope.medicaid_waiver", "scope.noncitizen", "scope.nonresident", "scope.passive",
                           "scope.pay_no_w2", "scope.reservist_repaid", "scope.treaty"),
    "scope.other_line16": ("scope.cfc", "scope.education_recapture", "scope.f8615", "scope.f8814", "scope.f8978", "scope.foreign_shares",
                           "scope.income_averaging", "scope.pfic", "scope.unearned_2700"),
    "ira.special": ("ira.care_payments", "ira.deferred_comp", "ira.fellowship"),
    "ssb.lump_sum": ("ssb.lump_elect", "ssb.prior_year_pay"),
    "ssb.pub915": ("ssb.ira_covered", "ssb.repaid_more"),
    "f8962.alloc": ("f8962.divorced_enrolled", "f8962.shared_policy"),
    "f8962.other": ("f8962.a_zero_paid", "f8962.hra", "f8962.incarcerated", "f8962.job_offer", "f8962.mec_government",
                    "f8962.mec_job_affordable", "f8962.mec_job_enrolled", "f8962.mec_other", "f8962.medicaid_reversed",
                    "f8962.no_family", "f8962.not_lawful", "f8962.other_coverage", "f8962.unpaid"),
    "f8962.premium_adjust": ("f8962.midmonth_start", "f8962.premium_refunded"),
}
# The amounts beneath those screens, zero (the old screen's line, now derived, was zero).
SCREEN_AMOUNTS_ZERO = ("s1.alaska_dividend", "s1.jury_pay", "s1.prizes", "s1.hobby_income", "s1.scholarship_taxable", "s2.amt_pab")
# Form 5695's kinds of property (engine/src/generate.ts, F5695_PART1_KINDS and F5695_PART2_KINDS), each Yes when its cost
# is drawn: the costs of each kind as the generator states them.
F5695_KINDS = {"solar": ("line1",), "solar_water": ("line2",), "wind": ("line3",), "geothermal": ("line4",), "insulation": ("line18a",),
               "doors": ("line19a", "line19d_i", "line19d_ii", "line19e"),
               "windows": ("line20a_i", "line20a_ii", "line20a_iii", "line20a_iv", "line20b"),
               "heat_pump": ("line29a", "line29b"), "hp_water_heater": ("line29c", "line29d"), "central_ac": ("line22a", "line22b"),
               "water_heater": ("line23a_i", "line23a_ii", "line23b"), "furnace": ("line24a", "line24b"), "biomass": ("line29e", "line29f"),
               "panel": ("line25c",), "audit": ("line26b",)}


def redraft_answers(case):
    """Turn the working answers of a generated case into the interview's questions (see PERSON_WORKING). A person's
    birth year is the one that makes the person's age at the end of the year; a filer whose Health Savings Account
    answer drawn is the age-55 addition and who is younger is 56 (the age the UsTaxes adapter gave such a filer), so
    that every engine and the project read the same person. The person's facts keep the age, and `hsa_age55` the
    addition's answer, for the adapters."""
    inputs, facts = case["inputs"], case["facts"]
    hsa_age55 = bool(inputs.pop(f"{HSA}.age55", False))
    if hsa_age55 and facts.get("age", 40) < 55:
        facts["age"] = 56
    facts["hsa_age55"] = facts.get("age", 40) >= 55 if f"$f8889@{TAXPAYER}" in inputs and "hsa" in case["features"] else False
    for role in inputs.get("$person", []):
        P = f"person[{role}]"
        age = facts.get("age", 40) if role == "taxpayer" else facts.get("spouse_age", 40)
        for k in PERSON_WORKING:
            inputs.pop(f"{P}.{k}", None)
        inputs[f"{P}.birth_year"] = int(Y) - age
        for k in PERSON_NO:
            inputs[f"{P}.{k}"] = False
        ira = inputs.get(f"{P}.ira_trad", 0) > 0 or inputs.get(f"{P}.sav_roth", 0) > 0 or any(
            inputs.get(f"{P}.retirement[{k}].account") == "traditional_ira" for k in inputs.get(f"$retirement@{P}", []))
        inputs[f"{P}.ira_owner"] = ira
        # A Form 1099-R of an IRA: the special-situations screen (answered No) is now the questions an IRA's form is
        # asked, each No; nothing went into another retirement account (box 1 is taxable).
        for k in inputs.get(f"$retirement@{P}", []):
            E = f"{P}.retirement[{k}]"
            inputs.pop(f"{E}.code_screen", None)
            assert inputs.pop(f"{E}.special") is False, case["id"]
            for q in ("charity_hsa", "ira_basis", "ira_returned", "disaster", "rollover_any"):
                inputs[f"{E}.{q}"] = False
    # The household: a joint filer married at the end of the year; a single filer or head of household never married.
    joint = inputs["f1040.status"] == "mfj"
    for k in ("household.married", "household.unmarried"):
        inputs.pop(k, None)
    inputs["household.ever_married"] = joint
    if joint:
        inputs["household.married_dec31"] = True
    for screen, questions in SCREENS_NO.items():
        assert inputs.pop(screen, False) in (False, 0), (case["id"], screen)
        for q in questions:
            inputs[q] = False
    for k in SCREEN_AMOUNTS_ZERO:
        inputs[k] = 0
    for k in ("s179.line10",):
        inputs.pop(k, None)
    # Parents the interview now asks before amounts the generator states: each from the amounts it opens.
    inputs["ssb.any"] = inputs.get("ssb.benefits", 0) > 0
    inputs["f1040.withheld_other_any"] = inputs.get("f1040.line25b", 0) > 0 or inputs.get("f1040.line25c_other", 0) > 0
    inputs["f1040.estimated_any"] = inputs.get("f1040.line26", 0) > 0
    inputs["sli.any"] = inputs.get("sli.interest", 0) > 0
    # No mortgage over the limit or unreported, no foreign tax deducted instead of credited, no alimony, every sale
    # listed on Form 8949 (the generator's route), no care provider when no care was paid.
    inputs.update({"sa.mortgage_unreported": False, "sa.mortgage_over_limit": False, "sa.foreign_tax_deduct": False,
                   "s1.alimony_any": False, "sli.unqualified_any": False, "sli.assisted_any": False, "sd.route_each": False})
    # No digital asset received or disposed of (the generator draws boxes A, B, D and E only).
    inputs["f1040.digital_assets"] = False
    # Form 1099-DIV: the boxes other than 1a, 1b, 2a, 5, 7 and 12 are asked beneath their own parent.
    inputs["div.other_boxes"] = any(inputs.get(f"div.{b}", 0) for b in ("box2b", "box2c", "box2d", "box3", "box9", "box10", "box13"))
    # Foreign tax on a return with no dividends and no interest was paid to another country directly: the foreign
    # question is Yes (and none of the Schedule 3 items beneath it applies, nor a carryover of unused foreign tax), so the
    # foreign tax is asked.
    if inputs.get("ftc.taxes", 0) > 0 and not inputs.get("div.any") and not any(
            inputs.get(f"interest[{k}].amount", 0) for k in inputs.get("$interest", [])):
        inputs.update({"s3.foreign_any": True, "s3.section965": False, "s3.section960c": False, "s3.virgin_islands": False,
                       "ftc.carryover": False})
    inputs["s1.uc_any"] =inputs.get("s1.uc_paid", 0) > 0 or inputs.get("s1.uc_repaid", 0) > 0
    inputs["sa.mortgage_other_use"] = False
    inputs.setdefault("$dcprov", [])
    # Form 2441's questions on a return with no care paid: none applies (the answers the care branch gives).
    inputs.update({k: v for k, v in (("f2441.student", False), ("f2441.unable", False),
                                     ("f2441.care_other", False), ("f2441.nondependent", False), ("f2441.prior_year", False),
                                     ("f2441.other_care_expenses", 0), ("f2441.line13", 0), ("f2441.line14", 0),
                                     ("f2441.plans_differ", False), ("f2441.plan_max", 500_000)) if k not in inputs})
    for k in inputs.get("$sc@person[taxpayer]", []):
        inputs[f"person[taxpayer].sc[{k}].goods"] = False
        inputs[f"person[taxpayer].sc[{k}].employees"] = False
        inputs[f"person[taxpayer].sc[{k}].travel_meals"] = False
    for role in inputs.get("$person", []):
        inputs.setdefault(f"person[{role}].eligible_educator", False)
        for k in inputs.get(f"$tipjob@person[{role}]", []):
            for q in ("charged", "other_work", "unlawful"):
                inputs[f"person[{role}].tipjob[{k}].{q}"] = False
    if joint:
        inputs["household.considered_unmarried"] = False
    # Form 5695's answers about the home, for a return with only one part's costs drawn.
    for k in ("business_use", "joint_occupancy", "separate_homes", "condo", "construction_later", "line5a", "line7a"):
        inputs.setdefault(f"f5695.{k}", False)
    inputs.setdefault("f5695.battery_cost", 0)
    inputs.setdefault("f5695.carry_in", 0)
    # Every generated child has a social security number issued before the return's due date.
    for k in inputs.get("$dependent", []):
        inputs[f"dependent[{k}].edu_tin_issued"] = True
    # Form 5695: the two part screens become the parent and the kinds of property whose costs are drawn.
    part1, part2 = inputs.pop("f5695.part1_any", False), inputs.pop("f5695.part2_any", False)
    inputs["f5695.any"] = bool(part1 or part2)
    for kind, costs in F5695_KINDS.items():
        inputs[f"f5695.{kind}"] = any(inputs.get(f"f5695.{c}", 0) for c in costs)
    # A Form 1095-A with the same columns A and B every month, column B as the Marketplace figured it.
    for k in inputs.get("$f1095a", []):
        E = f"f1095a[{k}]"
        uniform = inputs.pop(f"{E}.uniform")
        inputs.update({f"{E}.same_months": uniform, f"{E}.b_blank": False, f"{E}.b_changed": False,
                       f"{E}.b_doubt": False, f"{E}.b_fixed_same": uniform})


# --check-project: the light tier's check of the generator against the current build (check-all step engine_cases),
# on a sample of each kind of return. The engine differential, which runs only in the release's full tier, fails when
# the project leaves a line uncomputed on more than its floor of the cases (compare.py, NOT_COMPUTED_FLOOR) and stops
# when the evaluator rejects a case's inputs; a renamed or new input the generator does not know causes both.
CHECK_SAMPLE = {"count": 40, "joint": 20, "se": 20}
CHECK_LINES = ("f1040.line24", "f1040.line37")
CHECK_FLOOR = 0.05


def check_project(cases):
    """The project's evaluator on `cases`: no case rejected, and Form 1040 lines 24 and 37 a money value or a refusal
    on all but CHECK_FLOOR of them. Prints the result; returns the exit status."""
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "cases.json"
        path.write_text(json.dumps(cases))
        r = subprocess.run(["node", str(ROOT / "engine" / "dist" / "main.js"), "eval", "--year", Y, "--batch", str(path),
                            "--target", ",".join(CHECK_LINES)], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"engine cases: the project's evaluator failed (exit {r.returncode}):\n{r.stderr}", file=sys.stderr)
        return 1
    out = json.loads(r.stdout)["cases"]
    rejected, open_, inputs = [], [], {}
    for c in cases:
        res = out[c["id"]]
        if "error" in res:
            rejected.append(f"{c['id']}: {res['error']}")
            continue
        for line in CHECK_LINES:
            v = res["values"].get(line, {}).get("value", {})
            if v.get("kind") not in ("money", "refusal"):
                open_.append(c["id"])
                inputs[v.get("input") or v.get("reason") or v.get("kind")] = inputs.get(v.get("input") or v.get("reason") or v.get("kind"), 0) + 1
                break
    problems = []
    if rejected:
        problems.append(f"{len(rejected)} case(s) rejected by the project's evaluator, e.g. " + "; ".join(rejected[:3]))
    if len(open_) > CHECK_FLOOR * len(cases):
        problems.append(f"{len(open_)} of {len(cases)} cases leave {' or '.join(CHECK_LINES)} without a value "
                        f"(more than {CHECK_FLOOR:.0%}); unanswered: " + ", ".join(f"{k} ({n})" for k, n in sorted(inputs.items())))
    for p in problems:
        print(f"engine cases: {p}", file=sys.stderr)
    if problems:
        print("engine cases: the generator (tools/engines/generate_cases.py) writes an input the build does not have, or "
              "leaves one the interview now asks unanswered", file=sys.stderr)
        return 1
    print(f"engine cases: {len(cases)} generated returns evaluated by the project; {len(open_)} without a value on "
          f"{' or '.join(CHECK_LINES)}; 0 rejected")
    return 0


def generate(count, joint, se, seed):
    rng = random.Random(seed)
    cases = [gen_case(rng, i) for i in range(count)]
    cases += [make_joint(gen_case(random.Random(f"mfj-base:{seed}:{j}"), 100_000 + j), j) for j in range(joint)]
    cases += [make_se(gen_case(random.Random(f"se-base:{seed}:{j}"), 200_000 + j), j) for j in range(se)]
    # The dividends question agrees with the amounts it gates, answered once every amount is final.
    for c in cases:
        c["inputs"]["div.any"] = any(c["inputs"].get(k, 0) != 0 for k in DIV_ANY_GATED)
        redraft_answers(c)
        fit_to_year(c["inputs"])
    return cases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1000)
    ap.add_argument("--joint", type=int, default=400)
    ap.add_argument("--se", type=int, default=300)
    ap.add_argument("--seed", type=int, default=20260101)
    ap.add_argument("--out")
    ap.add_argument("--check-project", action="store_true",
                    help="evaluate a sample of each kind in the built project instead of writing cases")
    a = ap.parse_args()
    if a.check_project:
        sys.exit(check_project(generate(**CHECK_SAMPLE, seed=a.seed)))
    if not a.out:
        ap.error("--out is required")
    cases = generate(a.count, a.joint, a.se, a.seed)
    with open(a.out, "w") as f:
        json.dump(cases, f)
    print(f"generated {len(cases)} cases (seed {a.seed}) -> {a.out}")


if __name__ == "__main__":
    main()
