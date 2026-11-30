// Generated whole-return inputs: a fast-check arbitrary over every declared
// input of the supported slice, biased toward zeros, small amounts and the
// boundaries the worksheets branch on. Used by the property tests, by the
// comparison with the Lean evaluator (compare.ts) and as the seed of the
// branch-covering inputs for class M hand-work (design 2.10). The first two
// share one corpus, defined at the end of this file (corpusReturns).
//
// Every declared root input receives a value (money inputs not modelled
// below are zero nine times in ten), so an `unknown` in a result means the
// data asked for something undeclared, not that the generator forgot a key.
import fc from "fast-check";
import type { CanonicalData, FormDoc, Inputs, Line } from "./types.js";
import { YEAR } from "./year.js";
import { cohereSpouseHsa } from "./hsa-calendar.js";
import { evaluate } from "./eval.js";

// The questions the vehicle screen and the equipment screen were taken apart into (scveh.screen and asset.screen are
// now derived from them). A generated return answers each the way that refuses nothing: no, and yes to having records.
const VEHICLE_SCREEN = ["records", "got_other", "acquired_before_bonus_date", "used_before", "bonus_excluded", "prior_bonus", "prior_smr", "prior_low_use", "converted", "disposed", "basis_changed", "short_year", "for_hire", "investment", "method_other", "others_use", "leasing", "exempt_use", "qbu_low"];
const ASSET_SCREEN = ["kind_excluded", "software", "software_spread", "industry", "industry_item", "long_production", "got_other", "acquired_before_bonus_date", "used_before", "ended_this_year", "basis_changed", "use_changed", "short_year", "method_other", "ads_required", "outside_use", "qbu_low"];

const WAGE_BASE = 17_610_000; // Social Security wage base, cents
const ADDL_MEDICARE_START = 20_000_000;

function halfUp(n: number, d: number): number { return Math.floor((2 * n + d) / (2 * d)); }
function rate(amount: number, num: number, den: number): number { return halfUp(amount * num, den); }

/** Root (non-collection) input lines keyed by input key, and the collection documents. */
const HSA = "person[taxpayer].f8889[hsa]";

export function declaredInputs(data: CanonicalData): { roots: Map<string, Line>; collections: FormDoc[] } {
  const roots = new Map<string, Line>();
  const collections: FormDoc[] = [];
  for (const doc of data.forms) {
    if (doc.collection) { collections.push(doc); continue; }
    for (const line of doc.lines) if (line.expr.op === "input") roots.set(line.id, line);
  }
  // The taxpayer's own person record is generated like a root form: one entry, keyed taxpayer.
  const person = data.forms.find((doc) => doc.id === "person");
  for (const line of person?.lines ?? []) {
    if (line.expr.op === "input") roots.set(`person[taxpayer].${line.id.slice("person.".length)}`, line);
  }
  // Every generated taxpayer has one Form 8889; with no contributions it computes zero.
  const hsa = data.forms.find((doc) => doc.id === "f8889");
  for (const line of hsa?.lines ?? []) {
    if (line.expr.op === "input") roots.set(`${HSA}.${line.id.slice("f8889.".length)}`, line);
  }
  return { roots, collections };
}

// Form 8889's first coverage question, agreeing with the drawn month counts: one coverage type in all twelve
// months is that type all year; anything else is a change, whose month counts are then read.
function coverageYear(months: number, family: number): string {
  return months === 12 && family === 0 ? "self_only" : months === 12 && family === 12 ? "family" : "changed";
}

function defaultFor(data: CanonicalData, line: Line): number | boolean | string {
  if (line.type === "Bool") return false;
  if (line.type.startsWith("Enum(")) return data.params.enums[line.type.slice(5, -1)]!.values[0]!;
  return 0;
}

const money = (max: number): fc.Arbitrary<number> => fc.oneof(
  { weight: 2, arbitrary: fc.constant(0) },
  { weight: 3, arbitrary: fc.integer({ min: 0, max: Math.min(max, 5_000_000) }) },
  { weight: 3, arbitrary: fc.integer({ min: 0, max }) },
);
const rareMoney = (max: number, percent = 10): fc.Arbitrary<number> => fc.oneof(
  { weight: 100 - percent, arbitrary: fc.constant(0) },
  { weight: percent, arbitrary: fc.integer({ min: 1, max }) },
);
const rareTrue = (percent: number): fc.Arbitrary<boolean> => fc.oneof(
  { weight: 100 - percent, arbitrary: fc.constant(false) },
  { weight: percent, arbitrary: fc.constant(true) },
);
const pct = fc.integer({ min: 0, max: 100 });

// Bool inputs whose usual value is not "false, rarely true".
const BOOL_TRUE_PERCENT: Record<string, number> = {
  "div.basis_reconciled": 95,
  "ftc.all_passive": 90, "ftc.statements": 90, "ftc.eligible": 90,
  "sa.elect_itemize": 10,
  "person[taxpayer].eic_age25": 85, "eic.us_home": 95,
  "s1a.tips": 20, "s1a.overtime": 20, "s1a.carloan": 15, "person[taxpayer].died_before_65": 2,
  // Form 5695: each part's screen is sometimes yes; once inside, its eligibility answers and QMID
  // attestations are usually yes, so the parts are figured rather than mostly zero or refused.
  // The two answers drawn stand for the form's two parts (buildInputs spreads them over the kinds of property).
  "f5695.any": 15, "f5695.solar": 15,
  "f5695.line17a": 70, "f5695.line17b": 95, "f5695.line17c": 95, "f5695.line21a": 70, "f5695.line21b": 95,
  "f5695.qmid_doors": 95, "f5695.qmid_windows": 95, "f5695.qmid_ac": 95, "f5695.qmid_wh": 95,
  "f5695.qmid_furnace": 95, "f5695.qmid_enabling": 95, "f5695.qmid_hp": 95,
  "person[taxpayer].sav_born": 95,
};
const DEFAULT_TRUE_PERCENT = 10;

// Inputs the generator does not draw: each keeps its default (false, zero, the first enum value), so adding them
// leaves the random stream, and so every earlier generated return, unchanged. Schedule 1 line 1 (no state or local
// income tax refund and no other recovery); line 8 (gambling, Alaska Permanent Fund dividends, jury duty pay, prizes,
// hobby income, scholarships and its screen), line 24a and gambling losses on Schedule A line 16. The Form 5471 screen
// (no), and the dividends and foreign questions (set from the answers they gate, in buildInputs).
const F5695_PART1_KINDS = ["solar", "solar_water", "wind", "geothermal"];
const F5695_PART2_KINDS = ["insulation", "doors", "windows", "panel", "audit", "heat_pump", "hp_water_heater", "central_ac", "water_heater", "furnace", "biomass"];
const NOT_DRAWN = new Set([
  "refund.any", "refund.received", "refund.box8", "refund.other_year", "refund.paid_other_time", "refund.itemized", "refund.sales",
  "refund.exc_tax", "refund.exc_who", "refund.line5d_prior_year", "refund.line5e_prior_year", "refund.line17_prior_year",
  "refund.mfs_spouse_itemized", "refund.you_born", "refund.you_blind", "refund.spouse_born", "refund.spouse_blind",
  "s1.gambling_winnings", "s1.gambling_pro", "s1.alaska_dividend", "s1.jury_pay", "s1.prizes", "s1.hobby_income", "s1.scholarship_taxable",
  // The yes or no parents of those amounts and of alimony, the items the Schedule 1 line 8 screen was taken apart into,
  // and the state disability benefits screen (Schedule 1 line 9 refuses on it).
  "s1.winnings_any", "s1.alaska_any", "s1.jury_any", "s1.hobby_any", "s1.scholarship_any", "s1.alimony_any", "s1.uc_any",
  "s1.ltc_payout", "s1.stock_options", "s1.olympic", "s1.nqdc_pension", "s1.inmate_wages", "s1.digital_income", "s1.state_disability",
  // The items the Schedule 2 screens were taken apart into, except one each (s2.amt_business, s2.other_tax, and
  // f8959.territory_w2 for Form 8959), which are drawn where the screens were. The alternative minimum tax is figured
  // from the return; of its remaining questions, s2.amt_business stands where s2.amt_owed was drawn, and the
  // private activity bond amount and the boat question are not drawn.
  "s2.options_any", "s2.iso", "s2.iso_vested", "s2.amt_pab", "s2.amt_boat", "s2.w2_marks", "s2.household_help", "s2.household_employee", "s2.mortgage_subsidy", "s2.hsa_testing",
  "s2.credit_recapture", "s2.lookback",
  "s1.jury_to_employer", "sa.gambling_losses", "div.any", "div.other_boxes", "sb.nominee", "sb.bonds_any", "sb.form5471",
  "sb.account_any", "sb.asset_any", "sb.trust_any", "sb.company_any", "sb.territory_any",
  "sa.state_tax_other", "sa.property_tax_leave_out",
  "sa.mortgage_unreported", "sa.mortgage_over_limit", "sa.mortgage_other_use", "sa.sales_tax_wish", "sa.foreign_tax_deduct", "sa.estate_tax_income", "sa.bond_premium", "sa.debt_instrument_loss", "sa.pension_unrecovered", "sa.impairment_work",
  "sa.gst_paid", "sa.foreign_tax_noncreditable",
  // The credit questions asked of everyone, and the questions beneath them: none applies, except the tax credit
  // bond credit, which is drawn (rarely yes) so that some returns are refused for a credit this tool does not prepare.
  "s3.adoption_any", "s3.adoption", "s3.adoption_earlier", "s3.adoption_us", "ftc.carryover", "s3.ev", "s3.ev_dealer",
  "s3.ev_bought", "s3.ev_credit", "s3.ev_equipment", "s3.kerosene", "s3.kerosene_credit", "s3.prior_other_forms", "s3.prior_amt",
  "s3.prior_forms", "s3.farmland", "s3.farmland_deferral", "s3.foreign_any", "s3.section965", "s3.section960c", "s3.virgin_islands",
  "s3.repaid_income", "s3.disability_retired", "s3.elderly_credit", "s3.mcc",
  // Form 5695: the 2024 carryforward sits beneath s3.prior_other_forms, which is not drawn; the kinds of property are
  // set in buildInputs from the two answers that are drawn (f5695.any and f5695.solar, in the places of the two part
  // screens they replaced, so the random stream is the one it was).
  "f5695.carry", ...F5695_PART1_KINDS.filter((k) => k !== "solar").map((k) => `f5695.${k}`), ...F5695_PART2_KINDS.map((k) => `f5695.${k}`),
  // Student loan interest: the parent is set from the amount in buildInputs, and no generated return has an amount to leave out.
  "sli.any", "sli.unqualified_any", "sli.unqualified", "sli.assisted_any", "sli.assisted",
]);

// Root inputs that draw nothing: they keep their default (false or zero), so the random stream does not
// depend on them. The IRA deduction's: with no traditional IRA contribution amount, none of them is reached.
const UNDRAWN = new Set([
  "person[taxpayer].ira_trad", "person[taxpayer].ira_work_plan",
  "person[taxpayer].ira_basis", "person[taxpayer].ira_basis_adjusted", "person[taxpayer].ira_dist", "ira.deferred_comp", "ira.fellowship", "ira.care_payments", "ira.se_capital", "ira.deduct_less",
]);

// Money inputs the generator models with structure; every other declared
// money input is rarely nonzero.
// Money inputs not otherwise modelled that should often be nonzero: the Form 5695 costs, so the parts' caps and
// limits are reached when a part is answered Yes (applyScreens zeroes them when it is No).
const EXTRA_NONZERO_PERCENT: Record<string, number> = Object.fromEntries(
  ["line1", "line2", "line3", "line4", "battery_cost", "carry_in", "line18a", "line19a", "line19d_i", "line19d_ii", "line19e",
    "line20a_i", "line20a_ii", "line20a_iii", "line20a_iv", "line20b", "line22a", "line22b", "line23a_i", "line23a_ii", "line23b",
    "line24a", "line24b", "line25c", "line26b", "line29a", "line29b", "line29c", "line29d", "line29e", "line29f"].map((k) => [`f5695.${k}`, 50]));

const MODELLED = new Set([
  "f1040.line3a", "sb.ordinary_dividends", "qbi.dividends", "sd.distributions", "div.box2b", "div.box2d",
  "sa.line1", "sa.line5a", "sa.line5b", "sa.mortgage_interest", "sa.line11", "f4952.line1", "f4952.line4g", "ftc.taxes",
  "s1.uc_paid", "s1.uc_repaid", "person[taxpayer].educator_expenses", `${HSA}.line2`, `${HSA}.line9`, `${HSA}.months_eligible`, `${HSA}.months_family`, "sli.interest",
  "person[taxpayer].sav_roth",
]);

// Form 5329's per-person answers and Form 8889's box 1 answer (Stage 21): set by `putEarly` after every other draw from
// the derived stream, so the random stream does not depend on them. The foreign
// questions are likewise left unset until they are answered from their screens at the end of buildInputs.
const FOREIGN_PARENTS = ["sb.account_any", "sb.asset_any", "sb.trust_any", "sb.company_any", "sb.territory_any"];
const EARLY_ROOTS = ["x_prior09", "x_births", "x_hsa_value"].map((k) => `person[taxpayer].${k}`).concat(`${HSA}.employer_in_box1`);
const EARLY_SET = new Set([...EARLY_ROOTS, ...FOREIGN_PARENTS]);
// Form 8889's questions about the account, the coverage checks, the testing period and the distributions (the questions
// its one screen was taken apart into). None is drawn. Each Form 8889 keeps one drawn flag under HSA_FLAG, a key of no
// input that stands where the screen's answer stood, so the random stream is that of the returns generated with the
// screen; `putHsaAnswers`, after every other
// draw, removes the flag and gives these answers from it.
const HSA_FLAG = "unsupported";
const HSA_SITUATIONS = ["owner_died", "inherited_any", "archer", "ira_transfer", "excess_withdrawn", "mistake_repaid", "loan"] as const;
const HSA_LATE = [...HSA_SITUATIONS, "clear_all_year", "fsa", "spouse_family", "ira_prior", "testing_prior", "dist_code", "medical_all"];
const HSA_LATE_ROOTS = new Set(HSA_LATE.map((k) => `${HSA}.${k}`));

// Inputs given their "no" or zero answer on every generated return, or an answer derived from other draws, and drawn
// from no arbitrary, so the random stream is the same as without them: alimony, canceled debt and HSA distributions
// (Schedule 1 lines 2a, 8c, 8f, 19a); the marital answer (joint filers are married; a head of household is married on
// the household draw); the EIC SSN (the same as the employment-valid SSN); the filer's age under 16; a prior credit
// disallowance; a community property state; a registered domestic partnership; a spouse's death in 2025; a marriage
// ended in 2025 in a community property state; the qualifying surviving spouse tests (met, so a drawn qss status stays
// valid); the charitable-gifts and investment-interest gates (yes when a drawn answer they gate is not none).
// A person's birth-date facts are drawn as working answers under these names (they are not inputs) and turned into
// the one birth year, with the stated answers a year on a cut needs, by putBirthYear at the end of buildInputs.
const BIRTH_DRAWN = ["age65", "eic_age25", "died_before_65", "sav_born"].map((k) => `person[taxpayer].${k}`);
const BIRTH_WORKING = ["age65", "eic_under65", "eic_age25", "died_before_65", "sav_born", "under16", "edu_over18", "edu_age24", "ira_age50", "hsa_age55", "simple_age_w"];
const BIRTH_SET = ["birth_year", "born_jan1", "under16_at_year_end", "age50_at_year_end", "age55_at_year_end", "simple_age_at_year_end", "died_at_64"].map((k) => `person[taxpayer].${k}`);
// The questions person.x_other and person.ira_excess were taken apart into, and the IRA parent: none is drawn (no
// generated person has one of the situations); putPersonFacts sets each for every person, the IRA parent from the
// contributions drawn.
const PERSON_NO = ["x_edu_account", "x_edu_taxable", "x_edu_excess", "x_archer_excess", "x_ira_prior_excess", "x_hsa_prior_excess",
  "inherited_account", "rmd_missed", "ira_extra_left", "ira_recharacterized"];
const FIXED = new Set([
  ...PERSON_NO.map((k) => `person[taxpayer].${k}`), "person[taxpayer].ira_owner",
  "s1.alimony", "s1.alimony_received", "s1.alimony_paid", "s1.alimony_unsupported", "s1.cod_any", "s1.cod_amount",
  "s1.cod_bankrupt", "s1.cod_student_home", "s1.cod_gift", "s1.cod_price_cut", "s1.cod_stockholder", "s1.cod_business", "s1.cod_property", "s1.cod_interest", "s1.cod_not_liable", "s1.cod_joint_other",
  `${HSA}.line14a`, `${HSA}.rollover`, `${HSA}.medical`, `${HSA}.line17a`, `${HSA}.subject_part`,
  "household.married_dec31", "household.ever_married", "household.credit_disallowed", "household.community_property", "household.rdp", "household.spouse_died_this_year",
  "household.cp_married", "household.qss_eligible", "eic.died_this_year",
  "household.spouse_cp_domicile",
  "person[taxpayer].eic_ssn", ...BIRTH_SET,
  "clcw.spouse_screen", "clcw.prior_11", "clcw.prior_14", "clcw.prior_sd7", "clcw.prior_sd15", "clcw.prior_sd21",
  "f4952.prior_7", "f8960.prior_2i", "sa.gifts", "f4952.has_interest",
  "sa.home_owner", "sa.home_other", "sa.state_tax_any", "sa.state_tax_other_any", "sa.medical_any", "sa.medical_premiums", "sa.personal_property_tax_any", "sa.gift_carryover", "sa.property_tax_other_any",
  "f8962.shared_policy", "f8962.divorced_enrolled", "f8962.married_this_year", "f8962.other_coverage", "f8962.mec_job_enrolled", "f8962.job_offer", "f8962.mec_job_affordable", "f8962.mec_government", "f8962.mec_other", "f8962.hra", "f8962.not_lawful", "f8962.incarcerated", "f8962.no_family", "f8962.medicaid_reversed", "f8962.unpaid", "f8962.a_zero_paid", "f8962.midmonth_start", "f8962.premium_refunded", "f8962.same_state_counted", "f8962.estimate_100", "f8962.alien_below", "f8962.fpl_table",
  "f8863.paid", "f8863.ban",
  ...EARLY_ROOTS, ...HSA_LATE_ROOTS,
  ...["", "_1098t", "_inst", "_mat", "_a_this_year", "_a_next_year", "_refunds", "_over", "_line23", "_line24", "_line25", "_line26", "_ein",
    "_over18", "_age24", "_fulltime", "_half_support", "_parent"].map((k) => `person[taxpayer].edu${k}`),
]);

interface Employer { box1: number; box2pct: number; box7: number; over: number; deferral: number }
interface Sale { box: string; aggregate: boolean; code: string; special: boolean; aggregate_eligible: boolean; proceeds: number; reported_basis: number; correct_basis: number; wash_loss: number; invalid: boolean }
interface Gift { deduction: number; public_securities: boolean; special: boolean }
interface Dependent { relationship: string; age: number; younger: boolean; student: boolean; disabled: boolean; months: number; self_support: boolean; joint_return: boolean; citizen: boolean; canada_mexico: boolean; married: boolean; tin: boolean; work_ssn: boolean; gross_income: number; supported: boolean; kidnapped: boolean; other_claimant: boolean; other_nontaxpayer: boolean; divorced_rule: boolean; multiple_support: boolean; parent_home_paid: boolean; us_half: boolean; eic_ssn: boolean }
interface Household { taxpayer_tin: boolean; taxpayer_work_ssn: boolean; home_cost: boolean; unmarried: boolean; married: boolean }
interface Distribution { account: string; code: string; box1: number; box5: number; rollover: number; special: boolean; annuity: boolean; cost: number; used_last_year: boolean; last_line4: number; joint_life: boolean; age: number; combined_age: number; months: number; recovered: number; savExcluded: boolean }

interface TipJob { qualified: boolean; amount: number }
// A tip job's answers: every tip was received in a listed occupation, and a job that does not qualify in full is one
// with tips from other work as well (the mixed-tips refusal).
function putTipJob(inputs: Record<string, unknown>, key: string, t: TipJob): void {
  inputs[`${key}.listed`] = true; inputs[`${key}.other_work`] = !t.qualified; inputs[`${key}.charged`] = false;
  inputs[`${key}.unlawful`] = false; inputs[`${key}.tips`] = t.amount;
}
interface OvertimeJob { flsa: boolean; special: boolean; method: string; statement: number }
interface CarLoan { kind: string; requirements: boolean; vehicle: boolean; interest: number; mixed: boolean; financed: number; nonqualifying: number; down: number; refiBalance: number; refiWhole: boolean }
interface ScheduleOneA { tips: TipJob[]; overtime: OvertimeJob[]; loans: CarLoan[] }
interface SpouseHsa { has: boolean; months: number; familyMonths: number; decFamily: boolean; contrib: number; age55: boolean; agreed: boolean; allocated: number }
interface Spouse {
  employers: Employer[]; age65: boolean; blind: boolean; tin: boolean; work_ssn: boolean; died: boolean; eicAge: boolean;
  educator: number; eligible: boolean; tips: TipJob[]; overtime: OvertimeJob[]; hsa: SpouseHsa; roth: number; born: boolean;
}

interface Vehicle {
  standard: boolean; owned: boolean; year: number; business: number; commuting: number; other: number; parking: number;
  operating: number; lease: number; cost: number; passenger: boolean; s179: number; afterJan19: boolean; bonus: string;
  prior179: number; quarter: string; priorConv: string;
}
interface Asset { cls: number; year: number; cost: number; pct: number; listed: boolean; quarter: string; s179: number; afterJan19: boolean; bonus: string; priorConv: string; prior179: number; priorBonus: number }
interface Business {
  receipts: number; returns: number; other: number; expenses: number[]; inventory: boolean; purchases: number; endInv: number;
  home: boolean; sqft: number; homeSqft: number; health: boolean; premiums: number; ltc: { payments: number; age: string }[];
  vehicles: Vehicle[]; assets: Asset[];
}
interface Plan { kind: string; sepRate: number; sepContrib: number; deferral: number; age: string; formula: string; employer: number }

interface Adjustments {
  uc: number; ucRepaidPct: number; educator: number; sli: number;
  hsa: boolean; months: number; familyMonths: number; decFamily: boolean; contrib: number; employer: number;
}

interface Spec {
  status: string;
  profile: string;
  rrta: boolean;
  clean: boolean;
  badDividends: boolean;
  employers: Employer[];
  interest: number[];
  ordinary: number; qpct: number; qbipct: number;
  distributions: number; b2bpct: number; b2dpct: number;
  sales: Sale[];
  medical: number; saltIncome: number; saltRe: number; mortgage: number; cashGifts: number; gifts: Gift[];
  invInterest: number; election: number; ftcTaxes: number;
  dependents: Dependent[];
  spouse: Spouse;
  household: Household;
  pensions: Distribution[];
  benefits: number;
  adj: Adjustments;
  s1a: ScheduleOneA;
  flags: Record<string, boolean>;
  extras: Record<string, number>;
  roth: number;
  businesses: Business[]; plan: Plan; spouseBusinesses: Business[]; spousePlan: Plan;
  oi8z: { kind: string; amount: number }[];
  /** The seed of the return's derived streams (derivedStream), drawn last so every earlier draw is unchanged by it. */
  stream: number;
}

// The Schedule C expense lines the generator fills (Part II), each usually zero.
const SC_EXPENSES = ["line8", "line10", "line11", "line14", "line15", "line16a", "interest_other", "line17", "line18", "line19",
  "rent_equipment", "line20b", "line21", "line22", "line23", "line24a", "meals_50", "meals_80", "meals_100", "line25", "line26", "line48"];

function businessArbitrary(): fc.Arbitrary<Business> {
  const vehicle = fc.record<Vehicle>({
    standard: fc.boolean(), owned: rareTrue(85), year: fc.integer({ min: YEAR - 6, max: YEAR }),
    business: fc.integer({ min: 1_000, max: 30_000 }), commuting: rareMoney(5_000, 30), other: fc.oneof({ weight: 4, arbitrary: fc.integer({ min: 0, max: 4_000 }) }, { weight: 1, arbitrary: fc.integer({ min: 0, max: 30_000 }) }),
    parking: rareMoney(100_000, 30), operating: money(1_000_000), lease: money(800_000), cost: fc.integer({ min: 500_000, max: 8_000_000 }),
    passenger: rareTrue(85), s179: rareMoney(3_000_000, 15), afterJan19: rareTrue(80), bonus: fc.constantFrom("none", "none", "full", "forty"),
    prior179: rareMoney(1_000_000, 15), quarter: fc.constantFrom("q1", "q2", "q3", "q4"), priorConv: fc.constantFrom("hy", "hy", "hy", "mq1", "mq2", "mq3", "mq4"),
  });
  const asset = fc.record<Asset>({
    cls: fc.nat(), year: fc.oneof({ weight: 3, arbitrary: fc.constant(YEAR) }, { weight: 2, arbitrary: fc.integer({ min: YEAR - 20, max: YEAR - 1 }) }),
    cost: fc.integer({ min: 10_000, max: 5_000_000 }), pct: fc.oneof({ weight: 4, arbitrary: fc.constant(100) }, { weight: 1, arbitrary: fc.integer({ min: 1, max: 100 }) }),
    listed: rareTrue(10), quarter: fc.constantFrom("q1", "q2", "q3", "q4", "q4"), s179: rareMoney(2_000_000, 25), afterJan19: rareTrue(80),
    bonus: fc.constantFrom("none", "none", "full", "forty"), priorConv: fc.constantFrom("hy", "hy", "hy", "mq1", "mq2", "mq3", "mq4"),
    prior179: rareMoney(1_000_000, 10), priorBonus: rareMoney(1_000_000, 10),
  });
  return fc.record<Business>({
    receipts: money(25_000_000), returns: rareMoney(500_000, 10), other: rareMoney(500_000, 10),
    expenses: fc.array(rareMoney(3_000_000, 25), { minLength: SC_EXPENSES.length, maxLength: SC_EXPENSES.length }),
    inventory: rareTrue(20), purchases: money(5_000_000), endInv: money(2_000_000),
    home: rareTrue(20), sqft: fc.integer({ min: 20, max: 450 }), homeSqft: fc.integer({ min: 500, max: 3_000 }),
    health: rareTrue(15), premiums: money(2_000_000),
    ltc: fc.array(fc.record({ payments: money(800_000), age: fc.constantFrom("to40", "to50", "to60", "to70", "over70") }), { maxLength: 1 }),
    vehicles: fc.array(vehicle, { maxLength: 2 }), assets: fc.array(asset, { maxLength: 2 }),
  });
}

const planArbitrary = fc.record<Plan>({
  kind: fc.constantFrom("none", "none", "none", "none", "none", "none", "sep", "simple"), sepRate: fc.integer({ min: 1, max: 25 }),
  sepContrib: fc.oneof({ weight: 9, arbitrary: money(300_000) }, { weight: 1, arbitrary: money(7_000_000) }), deferral: fc.oneof({ weight: 9, arbitrary: money(1_000_000) }, { weight: 1, arbitrary: money(2_000_000) }), age: fc.constantFrom("under50", "under50", "age50", "age60_63"),
  formula: fc.constantFrom("match", "nonelective"), employer: fc.oneof({ weight: 9, arbitrary: money(60_000) }, { weight: 1, arbitrary: money(600_000) }),
});

/** One person's businesses: each Schedule C with its vehicles, other property and long-term care entries, and the
 * person's SEP or SIMPLE plan. Facts outside the tool's scope are given their supported answer; the screens that refuse
 * them are root inputs, varied with the other flags. */
function putBusinesses(data: CanonicalData, inputs: Inputs, P: string, list: Business[], plan: Plan): void {
  const classes = (data.tables.find((t) => t.id === "class_lives")?.rows ?? []).filter((r) => r.value !== "outside").map((r) => String(r.keys[0]));
  const keys = list.map((_, i) => `biz_${String.fromCharCode(97 + i)}`);
  inputs[`$sc@${P}`] = keys;
  list.forEach((b, i) => {
    const E = `${P}.sc[${keys[i]}]`;
    Object.assign(inputs, {
      [`${E}.statutory`]: false, [`${E}.passive`]: true, [`${E}.spouse_owned`]: false, [`${E}.method_other`]: false, [`${E}.special`]: false,
      [`${E}.at_risk`]: true, [`${E}.inventory_other`]: false, [`${E}.tips_ot`]: false, [`${E}.business_credit`]: false, [`${E}.fuel_credit`]: false,
      [`${E}.line1`]: b.receipts, [`${E}.line2`]: Math.min(b.returns, b.receipts), [`${E}.line6`]: b.other,
      [`${E}.line35`]: 0, [`${E}.line36`]: b.inventory ? b.purchases : 0, [`${E}.line37`]: 0, [`${E}.line38`]: 0, [`${E}.line39`]: 0,
      [`${E}.line41`]: b.inventory ? Math.min(b.endInv, b.purchases) : 0,
      [`${E}.ho_uses`]: b.home, [`${E}.hi_uses`]: b.health,
      // The three parents over the expense amounts are answered yes, so every amount below is read.
      [`${E}.employees`]: true, [`${E}.goods`]: true, [`${E}.travel_meals`]: true,
    });
    SC_EXPENSES.forEach((k, j) => { inputs[`${E}.${k}`] = b.expenses[j]!; });
    // Every field of the entry gets a value, as every root input does; the home office and health insurance
    // answers are read only when their question is answered yes.
    Object.assign(inputs, { [`${E}.ho_other`]: false, [`${E}.ho_sqft`]: b.home ? b.sqft : 0, [`${E}.ho_home_sqft`]: b.home ? Math.max(b.homeSqft, b.sqft) : 0,
      [`${E}.hi_screen`]: false, [`${E}.f7206_line1`]: b.health ? b.premiums : 0 });
    const ltc = b.health ? b.ltc : [];
    inputs[`$ltc@${E}`] = ltc.map((_, k) => (k === 0 ? "self" : `p${k}`));
    ltc.forEach((l, k) => { const L = `${E}.ltc[${k === 0 ? "self" : `p${k}`}]`; inputs[`${L}.payments`] = l.payments; inputs[`${L}.age`] = l.age; });
    inputs[`$scveh@${E}`] = b.vehicles.map((_, k) => `car_${k + 1}`);
    b.vehicles.forEach((v, k) => {
      const V = `${E}.scveh[car_${k + 1}]`;
      // The standard mileage rate only from the first year (owned) or for a whole lease; actual expenses otherwise.
      const method = v.standard ? "standard" : "actual";
      const s179 = method === "actual" && v.owned && v.year === YEAR ? Math.min(v.s179, v.cost) : 0;
      Object.assign(inputs, {
        [`${V}.method`]: method, [`${V}.owned`]: v.owned, [`${V}.placed_date`]: v.year, [`${V}.miles_business`]: v.business,
        [`${V}.miles_commuting`]: v.commuting, [`${V}.miles_other`]: v.other, [`${V}.parking`]: v.parking, [`${V}.smr_always`]: true, [`${V}.smr_first`]: false, [`${V}.fleet`]: false, [`${V}.lease_smr_before`]: false,
        [`${V}.operating`]: v.operating, [`${V}.employee_use`]: false, [`${V}.lease`]: v.lease, [`${V}.placed`]: `y${v.year}`, ...Object.fromEntries(VEHICLE_SCREEN.map((c) => [`${V}.${c}`, c === "records"])),
        [`${V}.cost`]: v.cost, [`${V}.passenger`]: v.passenger, [`${V}.suv`]: false, [`${V}.s179_elect`]: s179,
        [`${V}.after_jan19`]: v.afterJan19, [`${V}.bonus_choice`]: v.year === YEAR ? v.bonus : "none", [`${V}.bonus_same`]: true,
        [`${V}.prior_179`]: v.year === YEAR ? 0 : Math.min(v.prior179, v.cost), [`${V}.quarter`]: v.quarter, [`${V}.prior_conv`]: v.priorConv,
      });
    });
    inputs[`$asset@${E}`] = b.assets.map((_, k) => `item_${k + 1}`);
    b.assets.forEach((a, k) => {
      const A = `${E}.asset[item_${k + 1}]`;
      const now = a.year === YEAR;
      const businessCost = Math.floor((a.cost * a.pct) / 100);
      Object.assign(inputs, {
        [`${A}.class`]: classes[a.cls % Math.max(1, classes.length)], ...Object.fromEntries(ASSET_SCREEN.map((c) => [`${A}.${c}`, false])), [`${A}.placed`]: `y${a.year}`,
        [`${A}.cost`]: a.cost, [`${A}.pct`]: a.listed ? Math.max(a.pct, 51) : a.pct, [`${A}.listed`]: a.listed, [`${A}.quarter`]: a.quarter,
        [`${A}.s179`]: now && a.pct > 50 ? Math.min(a.s179, businessCost) : 0, [`${A}.not179`]: false, [`${A}.after_jan19`]: a.afterJan19,
        [`${A}.bonus_choice`]: a.bonus, [`${A}.bonus_same`]: true, [`${A}.prior_conv`]: a.priorConv,
        [`${A}.prior_179`]: now ? 0 : Math.min(a.prior179, businessCost), [`${A}.prior_bonus`]: now ? 0 : Math.min(a.priorBonus, Math.max(0, businessCost - Math.min(a.prior179, businessCost))),
      });
    });
  });
  {
    // The taxpayer's screens are root inputs, already varied with the other flags; the spouse's are set here.
    inputs[`${P}.se_screen`] ??= false;
    inputs[`${P}.plan`] = plan.kind;
    inputs[`${P}.plan_screen`] ??= false;
    // A plan's amounts only for a person who has that plan: an interview asks no one else for them,
    // and amounts for a plan the person lacks would trip that plan's limits on lines nothing reads.
    const sep = plan.kind === "sep", simple = plan.kind === "simple";
    Object.assign(inputs, { [`${P}.sep_rate`]: plan.sepRate, [`${P}.sep_contrib`]: sep ? plan.sepContrib : 0,
      [`${P}.simple_deferral`]: simple ? plan.deferral : 0, ...(simple ? { [`${P}.simple_age_w`]: plan.age } : {}), [`${P}.simple_kind`]: plan.formula,
      [`${P}.simple_employer`]: simple ? plan.employer : 0 });
  }
}

/** How a generated return's answers to the declared inputs are drawn. `stream` (the default, which the shared corpora
 * use): each from fast-check's random stream, in the order of the declared inputs, so an input added or removed moves
 * every draw after it and the whole return changes. `keyed`: each from the return's own seed and the input's id
 * (keyedUnit), so adding, removing or renaming an input changes that input's answer alone and every other answer of
 * every return stays as it was. */
export type Draws = "stream" | "keyed";

/** A number in [0, 1) fixed by a return's seed and a key: the `n`th of the key's own stream. */
function keyedUnit(stream: number, key: string, n = 0): number {
  const next = derivedStream(stream, `key:${key}`);
  for (let i = 0; i < n; i++) next();
  return next();
}
/** rareTrue's chance and rareMoney's amounts, keyed: true (or a nonzero amount from 1 to max) `percent` times in 100. */
const keyedTrue = (stream: number, key: string, percent: number): boolean => keyedUnit(stream, key) * 100 < percent;
const keyedRareMoney = (stream: number, key: string, max: number, percent: number): number =>
  keyedTrue(stream, key, percent) ? 1 + Math.floor(keyedUnit(stream, key, 1) * max) : 0;
/** money's amounts, keyed: zero, up to the smaller of max and $50,000, or up to max, in the weights 2, 3, 3. */
const keyedMoney = (stream: number, key: string, max: number): number => {
  const w = keyedUnit(stream, key) * 8;
  return w < 2 ? 0 : Math.floor(keyedUnit(stream, key, 1) * ((w < 5 ? Math.min(max, 5_000_000) : max) + 1));
};

export function returnArbitrary(data: CanonicalData, draws: Draws = "stream"): fc.Arbitrary<Inputs> {
  const { roots } = declaredInputs(data);
  const boolKeys = [...roots].filter(([k, l]) => l.type === "Bool" && !NOT_DRAWN.has(k) && !FIXED.has(k) && !UNDRAWN.has(k)).map(([k]) => k);
  boolKeys.push(...BIRTH_DRAWN);
  // The Form 8889 flag is drawn where the screen was: first of the form's yes/no answers.
  boolKeys.splice(boolKeys.findIndex((k) => k.startsWith(`${HSA}.`)), 0, `${HSA}.${HSA_FLAG}`);
  const extraKeys = [...roots].filter(([k, l]) => l.type !== "Bool" && !l.type.startsWith("Enum(") && !MODELLED.has(k) && !NOT_DRAWN.has(k) && !FIXED.has(k) && !UNDRAWN.has(k)).map(([k]) => k);
  const employer = fc.record<Employer>({
    box1: money(40_000_000),
    box2pct: fc.integer({ min: 0, max: 30 }),
    box7: rareMoney(2_000_000),
    over: rareMoney(200_000, 5),
    deferral: rareMoney(1_500_000, 35),
  });
  const sale = fc.record<Sale>({
    box: fc.oneof({ weight: 19, arbitrary: fc.constantFrom("A", "B", "C", "D", "E", "F") }, { weight: 1, arbitrary: fc.constantFrom("G", "H", "I", "J", "K", "L") }),
    aggregate: fc.boolean(),
    code: fc.constantFrom("none", "none", "B", "W", "BW"),
    invalid: rareTrue(5),
    special: rareTrue(5),
    aggregate_eligible: fc.boolean(),
    proceeds: money(10_000_000),
    reported_basis: money(10_000_000),
    correct_basis: money(10_000_000),
    wash_loss: rareMoney(100_000, 30),
  });
  const dependent = fc.record<Dependent>({
    relationship: fc.constantFrom("child", "child", "child", "sibling", "parent", "in_law", "household_member", "other"),
    age: fc.oneof({ weight: 3, arbitrary: fc.integer({ min: 0, max: 16 }) }, { weight: 1, arbitrary: fc.integer({ min: 17, max: 30 }) }, { weight: 1, arbitrary: fc.integer({ min: 31, max: 90 }) }),
    younger: rareTrue(90), student: rareTrue(30), disabled: rareTrue(5),
    months: fc.oneof({ weight: 4, arbitrary: fc.constant(12) }, { weight: 1, arbitrary: fc.integer({ min: 0, max: 12 }) }),
    self_support: rareTrue(5), joint_return: rareTrue(3), citizen: rareTrue(90), canada_mexico: rareTrue(20), married: rareTrue(3),
    tin: rareTrue(95), work_ssn: rareTrue(90), gross_income: rareMoney(1_000_000, 20), supported: rareTrue(90),
    kidnapped: fc.constant(false), other_claimant: rareTrue(3), other_nontaxpayer: fc.constant(false), divorced_rule: rareTrue(3), multiple_support: rareTrue(2), parent_home_paid: rareTrue(30),
    us_half: rareTrue(85), eic_ssn: rareTrue(90),
  });
  const household = fc.record<Household>({
    taxpayer_tin: rareTrue(97), taxpayer_work_ssn: rareTrue(93),
    home_cost: rareTrue(70), unmarried: rareTrue(90), married: rareTrue(15),
  });
  const distribution = fc.record<Distribution>({
    account: fc.constantFrom("traditional_ira", "traditional_ira", "plan", "plan", "roth_ira"),
    code: fc.constantFrom("normal_7", "normal_7", "normal_7", "death_4", "early_exception_2", "direct_rollover_G", "qualified_roth_Q", "other"),
    box1: money(6_000_000), box5: rareMoney(500_000, 20), rollover: rareMoney(3_000_000, 15),
    special: rareTrue(5), annuity: rareTrue(30),
    cost: money(20_000_000), used_last_year: rareTrue(40), last_line4: money(200_000),
    joint_life: rareTrue(30), age: fc.integer({ min: 50, max: 80 }), combined_age: fc.integer({ min: 100, max: 160 }),
    months: fc.oneof({ weight: 4, arbitrary: fc.constant(12) }, { weight: 1, arbitrary: fc.integer({ min: 1, max: 12 }) }),
    recovered: money(5_000_000),
    savExcluded: rareTrue(10),
  });
  const gift = fc.record<Gift>({
  deduction: fc.oneof({ weight: 3, arbitrary: money(500_000) }, { weight: 1, arbitrary: fc.integer({ min: 500_001, max: 2_000_000 }) }),
  public_securities: fc.boolean(),
  special: rareTrue(5),
});
  const spec = fc.record<Spec>({
    status: fc.constantFrom("single", "single", "single", "hoh", "mfj", "mfs", "qss"),
    profile: fc.constantFrom("wage", "wage", "wage", "investor", "low", "low", "retiree", "retiree"),
    rrta: rareTrue(3),
    clean: rareTrue(75),
    badDividends: rareTrue(3),
    employers: fc.array(employer, { minLength: 1, maxLength: 2 }),
    interest: fc.array(money(5_000_000), { maxLength: 2 }),
    ordinary: money(8_000_000), qpct: pct, qbipct: fc.integer({ min: 0, max: 20 }),
    distributions: money(2_000_000), b2bpct: rareMoney(100, 25), b2dpct: rareMoney(100, 25),
    sales: fc.array(sale, { maxLength: 3 }),
    medical: money(3_000_000), saltIncome: money(6_000_000), saltRe: money(2_000_000), mortgage: money(4_000_000),
    cashGifts: money(2_000_000), gifts: fc.array(gift, { maxLength: 2 }),
    invInterest: money(1_000_000), election: rareMoney(1_000_000, 20), ftcTaxes: rareMoney(45_000, 25),
    dependents: fc.array(dependent, { maxLength: 3 }),
    // Read only on a joint return: the spouse's own entry.
    spouse: fc.record<Spouse>({
      employers: fc.array(employer, { maxLength: 2 }), age65: rareTrue(25), blind: rareTrue(5), tin: rareTrue(97), work_ssn: rareTrue(93),
      died: rareTrue(3), eicAge: rareTrue(85), educator: rareMoney(60_000, 15), eligible: rareTrue(70),
      roth: rareMoney(700_000, 20), born: rareTrue(95),
      tips: fc.array(fc.record<TipJob>({ qualified: fc.constant(true), amount: money(3_000_000) }), { maxLength: 2 }),
      overtime: fc.array(fc.record<OvertimeJob>({ flsa: fc.constant(true), special: fc.constant(false), method: fc.constantFrom("premium", "employer_reported", "total_time_and_half"), statement: money(3_000_000) }), { maxLength: 1 }),
      hsa: fc.record<SpouseHsa>({ has: rareTrue(30), months: fc.oneof({ weight: 1, arbitrary: fc.constant(12) }, { weight: 1, arbitrary: fc.integer({ min: 1, max: 12 }) }),
        familyMonths: fc.integer({ min: 0, max: 12 }), decFamily: fc.boolean(), contrib: money(1_000_000), age55: rareTrue(25), agreed: rareTrue(20), allocated: money(855_000) }),
    }),
    household,
    pensions: fc.array(distribution, { minLength: 1, maxLength: 2 }),
    benefits: money(5_000_000),
    adj: fc.record<Adjustments>({
      uc: rareMoney(2_500_000, 15), ucRepaidPct: rareMoney(100, 20), educator: rareMoney(60_000, 10), sli: rareMoney(300_000, 20),
      hsa: rareTrue(15), months: fc.oneof({ weight: 1, arbitrary: fc.constant(12) }, { weight: 1, arbitrary: fc.integer({ min: 0, max: 12 }) }),
      familyMonths: fc.integer({ min: 0, max: 12 }), decFamily: fc.boolean(), contrib: money(1_000_000), employer: rareMoney(300_000, 30),
    }),
    // Schedule 1-A collections, read only when their part is claimed: employers with tips, employers
    // with overtime (every method, rarely a refused one) and car loans of each kind, sometimes mixed.
    s1a: fc.record<ScheduleOneA>({
      tips: fc.array(fc.record<TipJob>({ qualified: fc.oneof({ weight: 19, arbitrary: fc.constant(true) }, { weight: 1, arbitrary: fc.constant(false) }), amount: money(3_000_000) }), { maxLength: 3 }),
      overtime: fc.array(fc.record<OvertimeJob>({
        flsa: fc.oneof({ weight: 9, arbitrary: fc.constant(true) }, { weight: 1, arbitrary: fc.constant(false) }), special: rareTrue(5),
        method: fc.constantFrom("employer_reported", "premium", "total_time_and_half", "premium_double", "total_double", "employer_reported", "premium", "other"),
        statement: money(4_000_000) }), { maxLength: 2 }),
      loans: fc.array(fc.record<CarLoan>({
        kind: fc.constantFrom("original", "original", "original", "refinanced", "death"),
        requirements: fc.oneof({ weight: 9, arbitrary: fc.constant(true) }, { weight: 1, arbitrary: fc.constant(false) }),
        vehicle: fc.oneof({ weight: 9, arbitrary: fc.constant(true) }, { weight: 1, arbitrary: fc.constant(false) }),
        interest: money(1_500_000), mixed: rareTrue(25), financed: fc.integer({ min: 1, max: 8_000_000 }),
        nonqualifying: money(1_000_000), down: money(1_000_000), refiBalance: money(8_000_000),
        refiWhole: fc.oneof({ weight: 19, arbitrary: fc.constant(true) }, { weight: 1, arbitrary: fc.constant(false) }) }), { maxLength: 2 }),
    }),
    roth: rareMoney(700_000, 20),
    // Keyed draws: filled from the return's seed below, after every other draw.
    flags: draws === "keyed" ? fc.constant({}) : fc.record(Object.fromEntries(boolKeys.map((k) => [k, rareTrue(BOOL_TRUE_PERCENT[k] ?? DEFAULT_TRUE_PERCENT)]))),
    extras: draws === "keyed" ? fc.constant({}) : fc.record(Object.fromEntries(extraKeys.map((k) => [k, rareMoney(500_000, EXTRA_NONZERO_PERCENT[k] ?? 2)]))),
    // About a third of returns have a business; a joint return's spouse sometimes has one as well.
    businesses: fc.oneof({ weight: 6, arbitrary: fc.constant<Business[]>([]) }, { weight: 3, arbitrary: fc.array(businessArbitrary(), { minLength: 1, maxLength: 1 }) },
      { weight: 1, arbitrary: fc.array(businessArbitrary(), { minLength: 2, maxLength: 2 }) }),
    plan: planArbitrary,
    spouseBusinesses: fc.oneof({ weight: 4, arbitrary: fc.constant<Business[]>([]) }, { weight: 1, arbitrary: fc.array(businessArbitrary(), { minLength: 1, maxLength: 1 }) }),
    spousePlan: planArbitrary,
    // About one return in twelve lists a line 8z item, mostly of the two computed kinds; the rest exercise the refusals.
    oi8z: fc.oneof({ weight: 11, arbitrary: fc.constant<{ kind: string; amount: number }[]>([]) },
      { weight: 1, arbitrary: fc.array(fc.record({
        kind: fc.constantFrom("rtaa", "rtaa", "kickbacks", "kickbacks", "insurance_dividends", "recovery", "other"),
        amount: money(1_500_000) }), { minLength: 1, maxLength: 2 }) }),
    stream: fc.noBias(fc.nat({ max: 0x7fffffff })),
  });
  const keyed = (s: Spec): Spec => draws === "stream" ? s : {
    ...s,
    flags: Object.fromEntries(boolKeys.map((k) => [k, keyedTrue(s.stream, k, BOOL_TRUE_PERCENT[k] ?? DEFAULT_TRUE_PERCENT)])),
    extras: Object.fromEntries(extraKeys.map((k) => [k, keyedRareMoney(s.stream, k, 500_000, EXTRA_NONZERO_PERCENT[k] ?? 2)])),
  };
  return spec.map((s) => capGifts(data, dropUndeclared(data, buildInputs(data, keyed(s)))));
}

/** The tax year whose definitions this generator is written for: every input it sets must be declared there, and an
 * undeclared one is an error at evaluation, so a renamed or removed id is never skipped silently in that year. */
export const GENERATOR_YEAR = 2025;

/** The line id an input key answers: `person[taxpayer].f8889[hsa].x` answers `f8889.x`, a root key itself. */
export function inputLineId(key: string): string {
  const m = /([a-z0-9_]+)\[[^\]]*\]\.([^.[\]]+)$/.exec(key);
  return m ? `${m[1]}.${m[2]}` : key;
}

/** For a year other than GENERATOR_YEAR, the inputs fitted to the year's definitions, so the generator serves that
 * year's checks before it is rewritten for it: an answer to an input the year does not declare is removed (an input a
 * later year's operations remove, such as Form 5695's Part I and II answers in 2026; tools/year_shared_refs.py lists
 * every such id at adoption), and an enumerated answer the year's enumeration no longer lists (bonus_choice's forty in
 * 2026) becomes the enumeration's first value, the answer defaultFor gives. Roster keys (`$...`) are kept. In
 * GENERATOR_YEAR the inputs are returned unchanged. */
export function dropUndeclared(data: CanonicalData, inputs: Inputs): Inputs {
  if (data.params.tax_year === GENERATOR_YEAR) return inputs;
  const declared = new Map(data.forms.flatMap((d) => d.lines.filter((l) => l.expr.op === "input").map((l) => [l.id, l] as const)));
  for (const key of Object.keys(inputs)) {
    if (key.startsWith("$")) continue;
    const line = declared.get(inputLineId(key));
    if (!line) { delete inputs[key]; continue; }
    const values = line.type.startsWith("Enum(") ? data.params.enums[line.type.slice(5, -1)]?.values : undefined;
    if (values && typeof inputs[key] === "string" && !values.includes(inputs[key] as string)) inputs[key] = values[0];
  }
  return inputs;
}

/** Charitable gifts within the income limits that always bind (p526 pp. 22 and 25, as sa.charity_over_test applies
 * them): at most half of the adjusted gross income in all, the noncash gifts at most a quarter of it, so no generated
 * return is refused for its gifts or deducts more than the law allows. Gifts do not enter adjusted gross income, so it
 * is evaluated from the return as drawn; with none above zero the return gives nothing. A return refused before its
 * adjusted gross income keeps its gifts, which it never deducts. Applied after the draws, so the random stream is
 * unchanged. */
function capGifts(data: CanonicalData, inputs: Inputs): Inputs {
  const keys = (inputs["$gift"] as string[] | undefined) ?? [];
  const cash = (inputs["sa.line11"] as number | undefined) ?? 0;
  const noncash = keys.reduce((n, k) => n + ((inputs[`gift[${k}].deduction`] as number | undefined) ?? 0), 0);
  if (cash === 0 && noncash === 0) return inputs;
  const agi = evaluate(data, inputs, ["sa.agi"]).values.get("sa.agi");
  if (agi?.kind !== "money") return inputs;
  const cents = agi.cents;
  const totalCap = cents > 0 ? Math.floor(cents / 2) : 0;
  const noncashCap = cents > 0 ? Math.floor(cents / 4) : 0;
  if (cash + noncash <= totalCap && noncash <= noncashCap) return inputs;
  const out: Inputs = { ...inputs };
  let kept = 0;
  for (const k of keys) {
    const d = (out[`gift[${k}].deduction`] as number | undefined) ?? 0;
    const v = noncash > noncashCap ? Math.floor((d * noncashCap) / noncash) : d;
    out[`gift[${k}].deduction`] = v;
    kept += v;
  }
  out["sa.line11"] = Math.min(cash, totalCap - kept);
  if (totalCap === 0) {
    for (const k of keys) for (const f of Object.keys(out)) if (f.startsWith(`gift[${k}].`)) delete out[f];
    out["$gift"] = [];
  }
  out["sa.gifts"] = (out["sa.line11"] as number) > 0 || (out["$gift"] as string[]).length > 0 || out["sa.charity_limited"] === true;
  return out;
}

/** A screen and the amounts asked only after it is answered Yes. `entry` matches the collection entry the
 * screen belongs to (its fields and amounts are relative to that entry), or is null for root screens, whose
 * amounts are input keys or patterns over input keys. With several screens, the amounts are asked only when
 * every one is Yes. */
export interface Screen { entry: RegExp | null; when: string[]; amounts: (string | RegExp)[] }

/** The Form 5695 kinds of property, each with the costs asked only when it was installed. */
const F5695_KINDS: Record<string, string[]> = {
  solar: ["line1"], solar_water: ["line2"], wind: ["line3"], geothermal: ["line4"], insulation: ["line18a"],
  doors: ["line19a", "line19d_i", "line19d_ii", "line19e"], windows: ["line20a_i", "line20a_ii", "line20a_iii", "line20a_iv", "line20b"],
  heat_pump: ["line29a", "line29b"], hp_water_heater: ["line29c", "line29d"], central_ac: ["line22a", "line22b"],
  water_heater: ["line23a_i", "line23a_ii", "line23b"], furnace: ["line24a", "line24b"], biomass: ["line29e", "line29f"],
};
const F5695_SEC_A = ["line18a", "line19a", "line19d_i", "line19d_ii", "line19e", "line20a_i", "line20a_ii", "line20a_iii", "line20a_iv", "line20b"].map((k) => `f5695.${k}`);
const F5695_SEC_B = ["line22a", "line22b", "line23a_i", "line23a_ii", "line23b", "line24a", "line24b", "line25c", "line29a", "line29b", "line29c", "line29d", "line29e", "line29f"].map((k) => `f5695.${k}`);
const W2 = /^(?:.*\.)?w2\[[^\]]+\]$/;

/** The screens of the generated return whose No answer skips amounts. The generator draws every amount and then
 * zeroes those behind a No, so a generated return never answers a screen No while carrying its amounts (the
 * interview never asks them), while every value drawn is drawn as it would be without the zeroing. */
export const SCREENS: Screen[] = [
  ...Object.entries(F5695_KINDS).map(([kind, amounts]) => ({ entry: null, when: ["f5695.any", `f5695.${kind}`], amounts: amounts.map((k) => `f5695.${k}`) })),
  { entry: null, when: ["f5695.any", "f5695.line5a"], amounts: ["f5695.battery_cost"] },
  { entry: null, when: ["s3.prior_other_forms", "f5695.carry"], amounts: ["f5695.carry_in"] },
  { entry: null, when: ["f5695.line17a", "f5695.line17b", "f5695.line17c"], amounts: F5695_SEC_A },
  { entry: null, when: ["f5695.line21a", "f5695.line21b"], amounts: F5695_SEC_B },
  { entry: null, when: ["f5695.any", "f5695.panel", "f5695.line25a"], amounts: ["f5695.line25c"] },
  { entry: null, when: ["f5695.any", "f5695.audit", "f5695.line26a"], amounts: ["f5695.line26b"] },
  { entry: null, when: ["f2441.care"], amounts: [/^dependent\[[^\]]+\]\.dc_paid$/] },
  { entry: null, when: ["f2441.benefits"], amounts: ["f2441.line13", "f2441.line14", "f2441.other_care_expenses", "f2441.plan_max", /\.w2\[[^\]]+\]\.box10(?:_wages)?$/] },
  { entry: W2, when: ["box12_any"], amounts: ["box12_d", "box12_e", "box12_f", "box12_g", "box12_h", "box12_s", "box12_aa", "box12_bb", "box12_ee", "g_elective"] },
  { entry: /^person\[[^\]]+\]\.retirement\[[^\]]+\]$/, when: ["annuity"], amounts: ["cost", "recovered", "last_line4"] },
  { entry: /^person\[[^\]]+\]\.retirement\[[^\]]+\]$/, when: ["used_last_year"], amounts: ["last_line4"] },
  { entry: /^.*\.scveh\[[^\]]+\]$/, when: ["owned"], amounts: ["cost", "prior_179", "s179_elect"] },
  { entry: /^.*\.sc\[[^\]]+\]$/, when: ["hi_uses"], amounts: ["f7206_line1"] },
];

/** Each screen of `SCREENS` as it applies to one return: its input keys and the keys of its amounts present. */
export function screenInstances(inputs: Inputs): { screens: string[]; amounts: string[] }[] {
  const keys = Object.keys(inputs).filter((k) => !k.startsWith("$"));
  const out: { screens: string[]; amounts: string[] }[] = [];
  for (const s of SCREENS) {
    if (!s.entry) {
      out.push({ screens: s.when, amounts: keys.filter((k) => s.amounts.some((a) => (typeof a === "string" ? a === k : a.test(k)))) });
      continue;
    }
    const entries = new Set(keys.filter((k) => k.endsWith(`.${s.when[0]}`)).map((k) => k.slice(0, -s.when[0]!.length - 1)).filter((p) => s.entry!.test(p)));
    for (const p of entries) out.push({ screens: s.when.map((f) => `${p}.${f}`), amounts: s.amounts.map((a) => `${p}.${a as string}`).filter((k) => k in inputs) });
  }
  return out;
}

/** Zero the amounts behind every screen answered No. */
function applyScreens(inputs: Inputs): void {
  for (const { screens, amounts } of screenInstances(inputs)) {
    if (screens.every((k) => inputs[k] === true)) continue;
    for (const k of amounts) inputs[k] = 0;
  }
}

/** Form W-2 box 12 for the saver's credit: a code D elective deferral when the employer has one, no other code. */
function putBox12(inputs: Inputs, W: string, deferral: number): void {
  Object.assign(inputs, { [`${W}.box12_any`]: deferral > 0, [`${W}.box12_userra`]: false, [`${W}.box12_d`]: deferral,
    [`${W}.box12_e`]: 0, [`${W}.box12_f`]: 0, [`${W}.box12_g`]: 0, [`${W}.box12_h`]: 0, [`${W}.box12_s`]: 0, [`${W}.box12_aa`]: 0,
    [`${W}.box12_bb`]: 0, [`${W}.box12_ee`]: 0, [`${W}.g_governmental`]: false, [`${W}.g_elective`]: 0 });
}

function buildInputs(data: CanonicalData, s: Spec): Inputs {
  const { roots } = declaredInputs(data);
  const inputs: Inputs = {};
  for (const [key, line] of roots) if (!EARLY_SET.has(key) && !HSA_LATE_ROOTS.has(key)) inputs[key] = defaultFor(data, line);
  inputs[`${HSA}.${HSA_FLAG}`] = false;
  // Clean returns keep every out-of-scope flag at its usual value, so most
  // generated returns compute all the way through; the rest exercise gates.
  for (const [key, v] of Object.entries(s.flags)) inputs[key] = s.clean ? (BOOL_TRUE_PERCENT[key] ?? 0) >= 50 : v;
  for (const [key, v] of Object.entries(s.extras)) inputs[key] = s.clean ? 0 : v;
  // Form 5695: the answer drawn for f5695.any stands for Part I and the one drawn for f5695.solar for Part II, as the
  // two part screens did; every kind of a part drawn Yes was installed, so each of its costs is asked.
  const energy1 = inputs["f5695.any"] === true, energy2 = inputs["f5695.solar"] === true;
  inputs["f5695.any"] = energy1 || energy2;
  for (const k of F5695_PART1_KINDS) inputs[`f5695.${k}`] = energy1;
  for (const k of F5695_PART2_KINDS) inputs[`f5695.${k}`] = energy2;
  // The EIC's birth-date question agrees with the age-65 answer: no generated filer is born on January 1, 1961.
  inputs["person[taxpayer].eic_under65"] = inputs["person[taxpayer].age65"] !== true;
  inputs["f1040.status"] = s.status;
  // An investor has no wages and only qualified dividends and gains, which is
  // the only way the worksheets' upper skip rules and ceilings are reached. A
  // low earner has modest wages, little interest and no dividends or sales,
  // the returns on which the earned income credit is figured.
  const investor = s.profile === "investor";
  const low = s.profile === "low";

  inputs["$person"] = ["taxpayer"];
  inputs["person[taxpayer].role"] = "taxpayer";
  inputs["$f8889@person[taxpayer]"] = ["hsa"];
  inputs[`${HSA}.coverage_year`] = "changed";
  inputs["qbi.prior_form"] = false;
  inputs["qbi.carryforward"] = 0;
  putBusinesses(data, inputs, "person[taxpayer]", s.profile === "investor" || s.profile === "retiree" ? [] : s.businesses, s.plan);
  inputs["person[taxpayer].rrta"] = s.rrta;
  const employers = s.employers.map((_, i) => `emp_${String.fromCharCode(97 + i)}`);
  inputs["$w2@person[taxpayer]"] = employers;
  s.employers.forEach((e, i) => {
    const p = `person[taxpayer].w2[${employers[i]}]`;
    const box1 = investor ? 0 : low ? e.box1 % 7_000_000 : e.box1;
    const box7 = investor ? 0 : e.box7;
    const box3 = Math.min(box1, Math.max(0, WAGE_BASE - box7));
    const box5 = box1 + box7;
    inputs[`${p}.box1`] = box1;
    inputs[`${p}.box2`] = rate(box1, e.box2pct, 100);
    inputs[`${p}.box3`] = box3;
    inputs[`${p}.box7`] = box7;
    inputs[`${p}.box4`] = rate(box3 + box7, 62, 1000) + e.over;
    inputs[`${p}.box5`] = box5;
    inputs[`${p}.box6`] = rate(box5, 145, 10000) + (box5 > ADDL_MEDICARE_START ? rate(box5 - ADDL_MEDICARE_START, 9, 1000) : 0);
    // Form 2441 Part III: dependent care benefits on the first Form W-2 when the return has benefits, none in box 1.
    inputs[`${p}.box10`] = i === 0 && inputs["f2441.benefits"] === true ? box1 % 700_000 : 0;
    inputs[`${p}.box10_wages`] = 0;
    putBox12(inputs, p, Math.min(e.deferral, box1));
  });
  inputs["person[taxpayer].sav_roth"] = s.roth;

  const interest = investor ? [] : low ? s.interest.map((a) => a % 50_000) : s.interest;
  inputs["$interest"] = interest.map((_, i) => `bank_${String.fromCharCode(97 + i)}`);
  interest.forEach((a, i) => {
    inputs[`interest[bank_${String.fromCharCode(97 + i)}].amount`] = a;
    inputs[`interest[bank_${String.fromCharCode(97 + i)}].penalty`] = 0;
  });

  const ordinary = investor ? s.ordinary * 4 : low ? 0 : s.ordinary;
  inputs["sb.ordinary_dividends"] = ordinary;
  inputs["f1040.line3a"] = s.badDividends ? ordinary + 100 : rate(ordinary, investor ? 100 : s.qpct, 100);
  inputs["qbi.dividends"] = rate(ordinary, s.qbipct, 100);
  const distributions = low ? 0 : s.distributions;
  inputs["sd.distributions"] = distributions;
  const box2b = rate(distributions, s.b2bpct, 100);
  inputs["div.box2b"] = box2b;
  inputs["div.box2d"] = rate(distributions - box2b, s.b2dpct, 100);

  const sales = low ? [] : s.sales;
  inputs["$sales"] = sales.map((_, i) => `s${i + 1}`);
  sales.forEach((sale, i) => {
    // The aggregate route needs a basis-reported box (A or D), no code and
    // eligibility; code B needs a basis-reported box; a wash-sale loss cannot
    // be more than the loss on the sale (sales.wash_bad). Invalid entries keep
    // whatever came out so the gates are exercised too.
    const basisReported = sale.box === "A" || sale.box === "D";
    let code = sale.code;
    if (!sale.invalid && code.includes("B") && !basisReported) code = code === "B" ? "none" : "W";
    const route = sale.aggregate && (sale.invalid || (basisReported && code === "none" && sale.aggregate_eligible)) ? "aggregate" : "detail";
    const basis = basisReported && !code.includes("B") ? sale.reported_basis : sale.correct_basis;
    const loss = Math.max(0, basis - sale.proceeds);
    const wash = code.includes("W") ? (sale.invalid ? sale.wash_loss : Math.min(sale.wash_loss, loss)) : 0;
    const entry = { box: sale.box, route, code, aggregate_eligible: sale.aggregate_eligible,
      proceeds: sale.proceeds, reported_basis: sale.reported_basis, correct_basis: sale.correct_basis, wash_loss: wash };
    for (const [k, v] of Object.entries(entry)) inputs[`sales[s${i + 1}].${k}`] = v;
  });
  // The special-sale question is asked once for all the sales: a Yes when any invalid entry drew it.
  if (sales.length > 0) inputs["sd.special_any"] = sales.some((sale) => sale.invalid && sale.special);

  inputs["sa.line1"] = s.medical; inputs["sa.line5a"] = s.saltIncome; inputs["sa.line5b"] = s.saltRe;
  inputs["sa.mortgage_interest"] = s.mortgage; inputs["sa.line11"] = s.cashGifts;
  inputs["$gift"] = s.gifts.map((_, i) => `item_${String.fromCharCode(97 + i)}`);
  s.gifts.forEach((g, i) => { for (const [k, v] of Object.entries(g)) inputs[`gift[item_${String.fromCharCode(97 + i)}].${k}`] = v; });
  inputs["$dependent"] = s.dependents.map((_, i) => `dep_${String.fromCharCode(97 + i)}`);
  s.dependents.forEach((d, i) => { for (const [k, v] of Object.entries(d)) inputs[`dependent[dep_${String.fromCharCode(97 + i)}].${k}`] = v; });
  // An "other" household member's relationship is lawful (Step 4); answered without a draw, so the stream is unchanged.
  // The spouse-relative and returning-absence answers are fixed, and the all-year household answer follows the drawn months, so the stream is unchanged.
  s.dependents.forEach((d, i) => {
    const key = `dependent[dep_${String.fromCharCode(97 + i)}]`;
    inputs[`${key}.lawful`] = true;
    inputs[`${key}.spouse_relative`] = false;
    inputs[`${key}.qr_all_year`] = d.months === 12;
    inputs[`${key}.absence_no_return`] = false;
    // The plain parents of the dependent tests follow the drawn facts, so the stream and every value are unchanged: a
    // parent is Yes wherever the answer beneath it is. The ones that follow the age are given by putDependentAges.
    inputs[`${key}.lived_all_year`] = d.months === 12;
  });
  // Form 2441, derived from the generated facts so the random stream is unchanged: a child turning 13 is under 13
  // for part of the year and a permanently and totally disabled person cannot care for themselves (the expenses, which
  // vary with the age, are given by putDependentAges). One care provider, identified by its number.
  s.dependents.forEach((d, i) => {
    const D = `dependent[dep_${String.fromCharCode(97 + i)}]`;
    inputs[`${D}.dc_under13`] = true; inputs[`${D}.dc_incapable`] = d.disabled;
    // Care while 13 or older and disabled: for a disabled person who lived with you all year (read only at age 13).
    inputs[`${D}.dc_over12_care`] = d.disabled && d.months === 12;
    // No generated dependent was born, died, adopted or placed in 2025, so the part-year home answer is the half-year one.
    inputs[`${D}.part_year_home`] = d.months > 6;
  });
  inputs["$dcprov"] = ["prov_a"];
  inputs["$oi8z"] = s.oi8z.map((_, i) => `item_${String.fromCharCode(97 + i)}`);
  s.oi8z.forEach((o, i) => { inputs[`oi8z[item_${String.fromCharCode(97 + i)}].kind`] = o.kind; inputs[`oi8z[item_${String.fromCharCode(97 + i)}].amount`] = o.amount; });
  Object.assign(inputs, { "dcprov[prov_a].tin_kind": "tin", "dcprov[prov_a].household": false, "dcprov[prov_a].paid": 0, "dcprov[prov_a].related": false });
  const HOUSEHOLD_KEYS: Record<string, string> = { taxpayer_tin: "person[taxpayer].tin", taxpayer_work_ssn: "person[taxpayer].work_ssn", unmarried: "household.considered_unmarried", married: "household.married_dec31" };
  for (const [k, v] of Object.entries(s.household)) inputs[HOUSEHOLD_KEYS[k] ?? `household.${k}`] = v;
  // A joint filer is not considered unmarried: the head of household rule needs a separate return or a nonresident
  // alien spouse who has not elected to be treated as a resident, and neither files jointly.
  if (s.status === "mfj") inputs["household.considered_unmarried"] = false;
  // A joint filer is married; a head of household is married (considered unmarried) on the household draw; nobody else is.
  inputs["household.ever_married"] = true;
  inputs["household.married_dec31"] = s.status === "mfj" || (s.status === "hoh" && s.household.married);
  inputs["household.credit_disallowed"] = false;
  inputs["household.community_property"] = false;
  inputs["household.rdp"] = false;
  inputs["household.spouse_died_this_year"] = false;
  inputs["household.cp_married"] = false;
  inputs["household.spouse_cp_domicile"] = false;
  inputs["household.qss_eligible"] = true;
  inputs["eic.died_this_year"] = false;
  inputs["person[taxpayer].itin_applied"] = false;
  inputs["person[taxpayer].eic_ssn"] = inputs["person[taxpayer].work_ssn"];
  inputs["person[taxpayer].under16"] = false;
  // A retiree has Form 1099-R distributions and social security benefits; the other
  // profiles have neither. A Roth IRA is given code Q and a code that the
  // account does not allow is kept only on unclean returns, so the gates are exercised too.
  const retiree = s.profile === "retiree";
  const dists = retiree ? s.pensions : [];
  inputs["$retirement@person[taxpayer]"] = dists.map((_, i) => `r${i + 1}`);
  dists.forEach((d, i) => {
    const code = s.clean ? (d.account === "roth_ira" ? "qualified_roth_Q" : d.code === "qualified_roth_Q" || d.code === "other" ? "normal_7" : d.code) : d.code;
    const { savExcluded, special, ...fields } = d;
    // Form 8880 line 4: a plan distribution is sometimes from a military retirement plan, an IRA one sometimes inherited.
    // A special situation is given as the one question every Form 1099-R is asked (a disaster); a rollover and the
    // Simplified Method are stated with the plain questions they sit beneath.
    const entry = { ...fields, code, disaster: s.clean ? false : special, annuity: d.account === "plan" && d.annuity,
      cost_any: d.account === "plan" && d.annuity, rollover_any: code !== "direct_rollover_G" && Math.min(d.rollover, d.box1) > 0,
      box5: d.account === "plan" ? d.box5 : 0, rollover: Math.min(d.rollover, d.box1),
      sav_military: d.account === "plan" && savExcluded, sav_404k: false, sav_inherited: d.account !== "plan" && savExcluded };
    for (const [k, v] of Object.entries(entry)) inputs[`person[taxpayer].retirement[r${i + 1}].${k}`] = v;
  });
  inputs["ssb.any"] = retiree && s.benefits > 0;
  inputs["ssb.benefits"] = retiree ? s.benefits : 0;
  // Schedule 1 items: unemployment (with part of a current-year overpayment sometimes repaid), educator expenses,
  // student loan interest, and an HSA whose month counts are always possible (family months at most the
  // eligible months, December coverage present when eligible all year); the screens are flags.
  inputs["s1.uc_paid"] = s.adj.uc;
  inputs["s1.uc_repaid"] = Math.floor((s.adj.uc * s.adj.ucRepaidPct) / 100);
  inputs["person[taxpayer].educator_expenses"] = s.adj.educator;
  inputs["sli.any"] = s.adj.sli > 0;
  inputs["sli.interest"] = s.adj.sli;
  Object.assign(inputs, { "sli.unqualified_any": false, "sli.unqualified": 0, "sli.assisted_any": false, "sli.assisted": 0 });
  if (s.adj.hsa) {
    const months = s.adj.months, family = Math.min(s.adj.familyMonths, months);
    inputs[`${HSA}.coverage_year`] = coverageYear(months, family);
    inputs[`${HSA}.months_eligible`] = months;
    inputs[`${HSA}.months_family`] = family;
    inputs[`${HSA}.dec_coverage`] = months === 0 ? "none" : family === months ? "family" : family === 0 ? "self_only" : s.adj.decFamily ? "family" : "self_only";
    inputs[`${HSA}.line2`] = s.adj.contrib;
    inputs[`${HSA}.line9`] = s.adj.employer;
  }
  inputs["f4952.line1"] = s.invInterest;
  inputs["f4952.line4g"] = s.election;
  inputs["ftc.taxes"] = s.ftcTaxes;
  if (inputs["s1a.tips"] === true) {
    inputs["$tipjob@person[taxpayer]"] = s.s1a.tips.map((_, i) => `tip_${i + 1}`);
    s.s1a.tips.forEach((t, i) => putTipJob(inputs, `person[taxpayer].tipjob[tip_${i + 1}]`, t));
  }
  if (inputs["s1a.overtime"] === true) {
    inputs["$otjob@person[taxpayer]"] = s.s1a.overtime.map((_, i) => `ot_${i + 1}`);
    s.s1a.overtime.forEach((o, i) => {
      const k = `person[taxpayer].otjob[ot_${i + 1}]`;
      inputs[`${k}.flsa`] = o.flsa; inputs[`${k}.special_rule`] = o.special; inputs[`${k}.method`] = o.method; inputs[`${k}.statement`] = o.statement;
    });
  }
  if (inputs["s1a.carloan"] === true) {
    inputs["$carloan"] = s.s1a.loans.map((_, i) => `vin_${i + 1}`);
    s.s1a.loans.forEach((l, i) => {
      const k = `carloan[vin_${i + 1}]`;
      inputs[`${k}.kind`] = l.kind; inputs[`${k}.requirements`] = l.requirements; inputs[`${k}.vehicle`] = l.vehicle;
      inputs[`${k}.interest`] = l.interest; inputs[`${k}.mixed`] = l.mixed; inputs[`${k}.financed`] = l.financed;
      inputs[`${k}.nonqualifying`] = l.nonqualifying; inputs[`${k}.down`] = l.down;
      inputs[`${k}.refi_balance`] = l.refiBalance; inputs[`${k}.refi_whole`] = l.refiWhole;
      // Column (ii): part of the interest deducted on a Schedule C, when the return has one.
      inputs[`${k}.col_ii_input`] = s.businesses.length > 0 || s.spouseBusinesses.length > 0 ? Math.floor(l.interest / 4) : 0;
    });
  }
  // A joint return has an entry for your spouse, with its own facts, wages and entries.
  if (s.status === "mfj") {
    const sp = s.spouse, P = "person[spouse]", H = `${P}.f8889[hsa]`;
    inputs["$person"] = ["taxpayer", "spouse"];
    Object.assign(inputs, {
      [`${P}.role`]: "spouse", [`${P}.rrta`]: false, [`${P}.age65`]: sp.age65, [`${P}.blind`]: sp.blind, [`${P}.tin`]: sp.tin || sp.work_ssn,
      [`${P}.work_ssn`]: sp.work_ssn, [`${P}.eic_ssn`]: sp.work_ssn, [`${P}.under16`]: false, [`${P}.itin_applied`]: false,
      [`${P}.eic_age25`]: sp.eicAge || sp.age65, [`${P}.eic_under65`]: !sp.age65 && sp.eicAge,
      [`${P}.educator_expenses`]: sp.educator, [`${P}.eligible_educator`]: sp.eligible,
      [`${P}.sav_born`]: sp.born, [`${P}.sav_student`]: false, [`${P}.sav_claimed`]: false, [`${P}.sav_trad`]: false, [`${P}.sav_able`]: false,
      [`${P}.sav_roth`]: sp.roth, [`${P}.sav_voluntary`]: 0, [`${P}.sav_prior_joint`]: 0, [`${P}.sav_prior_other`]: 0,
      [`${P}.ira_trad`]: 0, [`${P}.ira_work_plan`]: false, [`${P}.ira_basis`]: 0,
      [`${P}.ira_basis_adjusted`]: false, [`${P}.ira_dist`]: false,
    });
    if (sp.age65) inputs[`${P}.died_before_65`] = sp.died;
    const keys = sp.employers.map((_, k) => `emp_${String.fromCharCode(97 + k)}`);
    inputs[`$w2@${P}`] = keys;
    // The generated distributions are the taxpayer's; your spouse has no Form 1099-R.
    inputs[`$retirement@${P}`] = [];
    sp.employers.forEach((e, k) => {
      const box1 = e.box1, box3 = Math.min(box1, Math.max(0, WAGE_BASE - e.box7)), box5 = box1 + e.box7;
      Object.assign(inputs, { [`${P}.w2[${keys[k]}].box1`]: box1, [`${P}.w2[${keys[k]}].box2`]: rate(box1, e.box2pct, 100), [`${P}.w2[${keys[k]}].box3`]: box3,
        [`${P}.w2[${keys[k]}].box7`]: e.box7, [`${P}.w2[${keys[k]}].box4`]: rate(box3 + e.box7, 62, 1000) + e.over,
        [`${P}.w2[${keys[k]}].box5`]: box5, [`${P}.w2[${keys[k]}].box6`]: rate(box5, 145, 10000) + (box5 > ADDL_MEDICARE_START ? rate(box5 - ADDL_MEDICARE_START, 9, 1000) : 0),
        [`${P}.w2[${keys[k]}].box10`]: 0, [`${P}.w2[${keys[k]}].box10_wages`]: 0 });
      putBox12(inputs, `${P}.w2[${keys[k]}]`, Math.min(e.deferral, box1));
    });
    inputs[`$tipjob@${P}`] = inputs["s1a.tips"] === true ? sp.tips.map((_, k) => `tip_${k + 1}`) : [];
    if (inputs["s1a.tips"] === true) sp.tips.forEach((tj, k) => putTipJob(inputs, `${P}.tipjob[tip_${k + 1}]`, tj));
    inputs[`$otjob@${P}`] = inputs["s1a.overtime"] === true ? sp.overtime.map((_, k) => `ot_${k + 1}`) : [];
    if (inputs["s1a.overtime"] === true) sp.overtime.forEach((o, k) => {
      const k2 = `${P}.otjob[ot_${k + 1}]`;
      inputs[`${k2}.flsa`] = o.flsa; inputs[`${k2}.special_rule`] = o.special; inputs[`${k2}.method`] = o.method; inputs[`${k2}.statement`] = o.statement;
    });
    const h = sp.hsa;
    inputs[`$f8889@${P}`] = h.has ? ["hsa"] : [];
    putBusinesses(data, inputs, P, s.spouseBusinesses, s.spousePlan);
    if (h.has) {
      const family = Math.min(h.familyMonths, h.months);
      Object.assign(inputs, { [`${H}.line2`]: h.contrib, [`${H}.line9`]: 0, [`${H}.${HSA_FLAG}`]: false,
        [`${H}.coverage_year`]: coverageYear(h.months, family), [`${H}.months_eligible`]: h.months,
        [`${H}.months_family`]: family, [`${P}.hsa_age55`]: h.age55, [`${H}.last_month`]: false,
        [`${H}.dec_coverage`]: h.months === 0 ? "none" : family === h.months ? "family" : family === 0 ? "self_only" : h.decFamily ? "family" : "self_only",
        [`${H}.allocation`]: h.agreed ? "agreed" : "equal", [`${H}.allocated`]: h.allocated,
        [`${H}.line14a`]: 0, [`${H}.rollover`]: 0, [`${H}.medical`]: 0, [`${H}.line17a`]: false, [`${H}.subject_part`]: 0 });
      // Your own Form 8889 uses the same allocation method; an agreed part is drawn from the same range.
      inputs[`${HSA}.allocation`] = h.agreed ? "agreed" : "equal";
      inputs[`${HSA}.allocated`] = Math.max(0, 855_000 - h.allocated);
    }
  }
  cohereSpouseHsa(inputs);
  applyScreens(inputs);
  putCarryovers(inputs, s.stream);
  putPtc(inputs, s.stream);
  putEdu(inputs, s.stream);
  putEarly(inputs, s.stream);
  // No dependent was born, died, adopted or placed in 2025. Set last, without a draw. They are read for a person who is not a qualifying
  // child and lived with you half the year or less (the household and dependent care tests).
  for (const k of (inputs["$dependent"] as string[] | undefined) ?? []) Object.assign(inputs, { [`dependent[${k}].born_died`]: false, [`dependent[${k}].placed`]: false });
  // The dividends question agrees with the amounts it gates, set last for the same reason.
  inputs["div.any"] = DIV_ANY_GATED.some((k) => inputs[k] !== 0);
  // The unemployment question agrees with the amount it gates, set last for the same reason.
  inputs["s1.uc_any"] = inputs["s1.uc_paid"] !== 0;
  // Foreign tax is asked of a filer with shares, interest or tax paid abroad: a return with foreign tax and no dividends says the last.
  if ((inputs["ftc.taxes"] as number) > 0 && inputs["div.any"] !== true) inputs["s3.foreign_any"] = true;
  // The bonds-and-loans question is yes exactly when the screen beneath it is; nominee income is never drawn.
  inputs["sb.bonds_any"] = inputs["sb.bond_special"] === true;
  // The question on the less common boxes of Form 1099-DIV is yes exactly when one of them holds an amount.
  inputs["div.other_boxes"] = DIV_OTHER_BOXES.some((k) => inputs[k] !== 0);
  // The foreign questions: an account abroad is yes exactly when one of the screens the foreign questions gate is
  // answered yes, a foreign trust when Schedule B line 8 is and a foreign company when the Form 5471 screen is; the
  // other two are no. Set last for the same reason.
  inputs["sb.account_any"] = FOREIGN_ANY_GATED.some((k) => inputs[k] === true);
  inputs["sb.asset_any"] = false;
  inputs["sb.trust_any"] = inputs["sb.line8"] === true;
  inputs["sb.company_any"] = inputs["sb.form5471"] === true;
  inputs["sb.territory_any"] = false;
  // The charitable-gifts and investment-interest gates: yes whenever an answer they gate is not none, so every drawn
  // answer is read. Set last, so no stream sees them.
  // The Schedule A parents agree with the amounts they gate in the same way, and their No-children are answered no.
  inputs["sa.home_owner"] = (inputs["sa.mortgage_interest"] as number) > 0 || (inputs["sa.line5b"] as number) > 0;
  inputs["sa.state_tax_any"] = (inputs["sa.line5a"] as number) > 0;
  inputs["sa.medical_any"] = (inputs["sa.line1"] as number) > 0;
  inputs["sa.personal_property_tax_any"] = ((inputs["sa.line5c"] as number | undefined) ?? 0) > 0;
  Object.assign(inputs, { "sa.home_other": false, "sa.state_tax_other_any": false, "sa.medical_premiums": false, "sa.gift_carryover": false, "sa.property_tax_other_any": false });
  inputs["sa.gifts"] = (inputs["sa.line11"] as number) > 0 || ((inputs["$gift"] as string[] | undefined) ?? []).length > 0 || inputs["sa.charity_limited"] === true;
  inputs["f4952.has_interest"] = (inputs["f4952.line1"] as number) > 0 || inputs["f4952.carryover"] === true;
  putHsaAnswers(inputs, s.stream);
  putBirthYear(inputs);
  putDependentAges(inputs);
  return inputs;
}

/** Each dependent's age and "younger" answer made possible beside the filers' birth years, which are known only once
 * putBirthYear has run. A child is at least 12 years younger than the older filer and a parent at least 12 years older
 * (a drawn age outside that is moved inside it); a dependent more than a year younger than the older filer is younger
 * than one of you, and one older than the older filer is not, so the drawn answer stands only between the two. */
function putDependentAges(inputs: Inputs): void {
  const years = ((inputs["$person"] as string[] | undefined) ?? []).map((p) => inputs[`person[${p}].birth_year`]).filter((y): y is number => typeof y === "number");
  const oldest = years.length ? YEAR - Math.min(...years) : null;
  for (const k of (inputs["$dependent"] as string[] | undefined) ?? []) {
    const D = `dependent[${k}]`;
    let age = inputs[`${D}.age`] as number;
    const relationship = inputs[`${D}.relationship`];
    if (oldest !== null) {
      if (relationship === "child" && age > oldest - 12) age = age % Math.max(1, oldest - 11);
      if (relationship === "parent" && age < oldest + 12) age = Math.min(105, oldest + 12 + (age % 30));
      inputs[`${D}.age`] = age;
      if (age < oldest - 1) inputs[`${D}.younger`] = true;
      else if (age > oldest) inputs[`${D}.younger`] = false;
    }
    // The answers that follow the age: the plain parents of the dependent tests (a parent is Yes wherever the answer
    // beneath it is, and a plain support answer agrees with the full test's) and the care expenses.
    const f = (x: string): boolean => inputs[`${D}.${x}`] === true;
    Object.assign(inputs, {
      [`${D}.ever_married`]: f("married") || f("joint_return") || age > 30,
      [`${D}.parents_apart`]: f("divorced_rule") || age % 3 === 0,
      [`${D}.own_money`]: f("self_support") || age >= 16,
      [`${D}.self_support_view`]: age % 2 === 0 ? "unsure" : f("self_support") ? "over_half" : "under_half",
      [`${D}.citizen_ssn`]: f("citizen") && f("tin") && f("work_ssn") && f("eic_ssn") && age % 2 === 1,
      [`${D}.supported_view`]: age % 2 === 0 ? "unsure" : f("supported") ? "over_half" : "under_half",
      // Asked only after a Yes to f2441.care (SCREENS), as applyScreens gives the other amounts.
      [`${D}.dc_paid`]: inputs["f2441.care"] === true ? (age * 37_000) % 900_000 : 0,
    });
  }
}

/** Each person's birth year from the working birth-date answers, which are then removed: 65 or older (1950; 1960 for
 * the final return of a person who died before reaching 65), 25 to 64 (1980; 1970 when 50 or older, or when the
 * spouse's health savings account was drawn as that of a person 55 or older, or the SIMPLE catch-up age drawn is 50 to
 * 59 or 64 and over; 1964 when it is 60 to 63), then the
 * education credit's ages (2001, 2004, 2007) and under 18 (2009). No generated person is born on January 1, in 1962,
 * 1966, 1971, 1976 or 2010, so the questions asked only of such a person are never reached. */
function putBirthYear(inputs: Inputs): void {
  for (const E of (inputs["$person"] as string[] | undefined) ?? ["taxpayer"]) {
    const P = `person[${E}]`;
    const w = (k: string): unknown => inputs[`${P}.${k}`];
    const age65 = w("age65") === true;
    const year = age65 ? (w("died_before_65") === true ? 1960 : 1950)
      : w("eic_age25") !== false ? (w("simple_age_w") === "age60_63" ? 1964
        : w("ira_age50") === true || w("hsa_age55") === true || w("simple_age_w") === "age50" ? 1970 : 1980)
      : w("edu_age24") === true ? 2001 : w("edu_over18") === true ? 2004 : w("sav_born") !== false ? 2007 : 2009;
    const died = w("died_before_65") === true;
    for (const k of BIRTH_WORKING) delete inputs[`${P}.${k}`];
    inputs[`${P}.birth_year`] = year;
    inputs[`${P}.born_jan1`] = false;
    inputs[`${P}.under16_at_year_end`] = false;
    // The answers asked only of a person born in a year that leaves them open (1976, 1971, 1962 or 1966, none of them
    // generated) are given as the year gives them.
    const age = YEAR - year;
    inputs[`${P}.age50_at_year_end`] = age >= 50;
    inputs[`${P}.age55_at_year_end`] = age >= 55;
    inputs[`${P}.simple_age_at_year_end`] = age < 50 ? "under50" : age >= 60 && age <= 63 ? "age60_63" : "age50";
    inputs[`${P}.died_at_64`] = year === 1960 && died;
    for (const k of PERSON_NO) inputs[`${P}.${k}`] = false;
    inputs[`${P}.ira_owner`] = inputs[`${P}.sav_trad`] === true || ((inputs[`${P}.sav_roth`] as number | undefined) ?? 0) > 0;
  }
}

/** Form 8889's answers that are not drawn, from each form's flag and a derived stream, after every other answer. A
 * flagged form is outside the tool for one of the situations asked of every account; no other form is. The coverage
 * checks agree with the month counts the generator gives (a year of one coverage type is twelve eligible months of that
 * type, with no general-purpose FSA and no family plan of the other spouse), so a return's answers never contradict
 * each other. No generated return has a testing period from 2024, a Form 1099-SA code or distributions that all paid
 * medical expenses. */
function putHsaAnswers(inputs: Inputs, stream: number): void {
  const next = derivedStream(stream, "hsa");
  for (const p of (inputs["$person"] as string[] | undefined) ?? []) for (const h of (inputs[`$f8889@person[${p}]`] as string[] | undefined) ?? []) {
    const H = `person[${p}].f8889[${h}]`;
    const flagged = inputs[`${H}.${HSA_FLAG}`] === true;
    delete inputs[`${H}.${HSA_FLAG}`];
    const situation = HSA_SITUATIONS[Math.floor(next() * HSA_SITUATIONS.length)]!;
    for (const k of HSA_SITUATIONS) inputs[`${H}.${k}`] = flagged && k === situation;
    // An inherited HSA refuses only in the case that is neither a spouse's nor another's of an earlier year.
    if (flagged && situation === "inherited_any") inputs[`${H}.inherited_case`] = "other";
    Object.assign(inputs, { [`${H}.clear_all_year`]: true, [`${H}.fsa`]: false, [`${H}.spouse_family`]: false,
      [`${H}.ira_prior`]: false, [`${H}.testing_prior`]: false, [`${H}.dist_code`]: false, [`${H}.medical_all`]: false });
  }
}

/** The amounts `div.any` gates directly (Form 1099-DIV boxes 1a, 2a, 3, 9, 10, 12 and 13). */
const DIV_ANY_GATED = ["sb.ordinary_dividends", "sd.distributions", ...["3", "9", "10", "12", "13"].map((b) => `div.box${b}`)];

/** The boxes of Form 1099-DIV asked only after a Yes to `div.other_boxes`. */
const DIV_OTHER_BOXES = ["2b", "2c", "2d", "2e", "2f", "3", "9", "10", "13"].map((b) => `div.box${b}`);

/** The screens the foreign questions gate (FinCEN Form 114, Form 8938, Schedule B line 8 and Form 5471). */
const FOREIGN_ANY_GATED = ["sb.fbar_required", "sb.form8938", "sb.line8", "sb.form5471"];

const MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"];

const EDU_ANSWERS = ["", "_1098t", "_over", "_line23", "_line24", "_line25", "_line26", "_ein"];
const EDU_AMOUNTS = ["_inst", "_mat", "_a_this_year", "_a_next_year", "_refunds"];

/** Form 8863 on about one return in eight, from a derived stream: one or two students among you, your spouse on a
 * joint return and the dependents, mostly American opportunity credit students, the rest lifetime learning credit
 * students (the credit claimed for 4 earlier years, no institution EIN, the first 4 years completed, or not
 * half-time), with expenses, course materials, tax-free assistance and refunds. Every other entry answers No with
 * zero amounts. Your line 7 answers agree with your other birth-date answers. The screens (a Form 8862 claim or ban,
 * an academic period whose assistance exceeds its expenses) are No, and a dependent student's TIN was issued by the
 * due date. */
function putEdu(inputs: Inputs, stream: number): void {
  const next = derivedStream(stream, "edu");
  const between = (lo: number, hi: number) => lo + Math.floor(next() * (hi - lo + 1));
  const persons = ((inputs["$person"] as string[] | undefined) ?? []).map((p) => `person[${p}]`);
  const deps = ((inputs["$dependent"] as string[] | undefined) ?? []).map((d) => `dependent[${d}]`);
  for (const E of [...persons, ...deps]) {
    for (const k of EDU_ANSWERS) inputs[`${E}.edu${k}`] = false;
    for (const k of EDU_AMOUNTS) inputs[`${E}.edu${k}`] = 0;
  }
  for (const E of deps) inputs[`${E}.edu_tin_issued`] = true;
  // Born before January 2, 2008 (sav_born), 2007 and 2002, and before January 2, 2001 (eic_age25), in order.
  for (const P of persons) {
    const old = inputs[`${P}.eic_age25`] === true || inputs[`${P}.age65`] === true;
    const adult = inputs[`${P}.sav_born`] !== false;
    const b2007 = adult && (old || next() < 0.6);
    Object.assign(inputs, { [`${P}.edu_over18`]: b2007, [`${P}.edu_age24`]: b2007 && (old || next() < 0.2),
      [`${P}.edu_fulltime`]: next() < 0.7, [`${P}.edu_half_support`]: next() < 0.6, [`${P}.edu_parent`]: next() < 0.9 });
  }
  inputs["f8863.ban"] = false;
  inputs["f8863.paid"] = false;
  if (next() >= 0.125) return;
  const pool = [...persons, ...deps];
  const students: string[] = [];
  const count = pool.length > 1 && next() < 0.3 ? 2 : 1;
  while (students.length < count) {
    const E = pool[Math.floor(next() * pool.length)]!;
    if (!students.includes(E)) students.push(E);
  }
  inputs["f8863.paid"] = true;
  for (const E of students) {
    const inst = between(50_000, 1_500_000);
    inputs[`${E}.edu`] = true;
    inputs[`${E}.edu_1098t`] = next() < 0.95;
    inputs[`${E}.edu_inst`] = inst;
    inputs[`${E}.edu_mat`] = next() < 0.5 ? between(0, 150_000) : 0;
    inputs[`${E}.edu_a_this_year`] = next() < 0.3 ? between(0, Math.floor(inst / 2)) : 0;
    inputs[`${E}.edu_a_next_year`] = next() < 0.05 ? between(0, 50_000) : 0;
    inputs[`${E}.edu_refunds`] = next() < 0.05 ? between(0, 50_000) : 0;
    // An AOC student passes lines 23 to 26 with the institution's EIN; an LLC student fails one of them.
    const why = next() < 0.75 ? "aoc" : (["line23", "ein", "ein", "line23", "line25", "line24"] as const)[Math.floor(next() * 6)]!;
    Object.assign(inputs, { [`${E}.edu_line23`]: why === "line23", [`${E}.edu_line24`]: why !== "line24",
      [`${E}.edu_line25`]: why === "line25", [`${E}.edu_line26`]: false, [`${E}.edu_ein`]: why !== "ein" });
  }
}

const RETIREMENT_FIELDS: Record<string, number | boolean | string> = {
  account: "traditional_ira", code: "normal_7", box1: 0, box5: 0, rollover: 0, annuity: false, cost: 0,
  used_last_year: false, last_line4: 0, joint_life: false, age: 50, combined_age: 100, months: 12, recovered: 0,
  sav_military: false, sav_404k: false, sav_inherited: false,
};
// Exceptions drawn for an early distribution, by kind of account (i5329 p. 5: 01 and 06 only for plans, 07 to 09 only
// for IRAs); the limited ones (05, 09, 19, 22, 23) are listed more than once.
const IRA_EXCEPTIONS = ["e09", "e09", "e19", "e19", "e22", "e23", "e05", "e12", "e02", "e03", "e07", "e08", "e21", "e10"];
const PLAN_EXCEPTIONS = ["e19", "e19", "e22", "e23", "e05", "e12", "e01", "e06", "e02", "e03", "e21", "e11"];

/** Form 5329 (Stage 21), from a derived stream after every other draw. Every person answers No to the parts not
 * prepared and every Form 1099-R No to its screens with no exception. On about one return in ten with a Form 1099-R,
 * one of your traditional IRA or plan distributions (sometimes two) is an early distribution: code 1 mostly, code S
 * on some traditional IRAs; about half claim an exception with the amount it covers, the limited ones (first home
 * with earlier first-home distributions, birth or adoption with a count, domestic abuse, emergency, medical)
 * sometimes over their limits and sometimes on both entries; on a joint return your spouse sometimes has an early
 * traditional IRA distribution as well. A Form 8889 with contributions answers the year-end value of the HSAs
 * (sometimes below the excess) and, with employer contributions, whether an excess is in Form W-2 box 1. */
function putEarly(inputs: Inputs, stream: number): void {
  const next = derivedStream(stream, "early");
  const between = (lo: number, hi: number) => lo + Math.floor(next() * (hi - lo + 1));
  const pick = <T>(xs: readonly T[]): T => xs[Math.floor(next() * xs.length)]!;
  const persons = ((inputs["$person"] as string[] | undefined) ?? []).map((p) => `person[${p}]`);
  for (const P of persons) {
    Object.assign(inputs, { [`${P}.x_prior09`]: 0, [`${P}.x_births`]: 0, [`${P}.x_hsa_value`]: 0 });
    for (const e of (inputs[`$retirement@${P}`] as string[] | undefined) ?? []) {
      Object.assign(inputs, { [`${P}.retirement[${e}].early_screen`]: false,
        [`${P}.retirement[${e}].exception`]: "none", [`${P}.retirement[${e}].exc_amount`]: 0 });
    }
    for (const h of (inputs[`$f8889@${P}`] as string[] | undefined) ?? []) {
      const H = `${P}.f8889[${h}]`;
      const own = Number(inputs[`${H}.line2`] ?? 0), employer = Number(inputs[`${H}.line9`] ?? 0);
      inputs[`${H}.employer_in_box1`] = employer > 0 && next() < 0.9;
      if (own + employer > 0) inputs[`${P}.x_hsa_value`] = next() < 0.25 ? between(0, own + employer) : own + employer + between(0, 2_000_000);
    }
  }
  const T = "person[taxpayer]";
  const entries = ((inputs[`$retirement@${T}`] as string[] | undefined) ?? [])
    .filter((e) => inputs[`${T}.retirement[${e}].account`] !== "roth_ira");
  if (entries.length === 0 || next() >= 0.1) return;
  const chosen = entries.length > 1 && next() < 0.3 ? entries.slice(0, 2) : [pick(entries)];
  let first: string | null = null;
  const early = (P: string, E: string, ira: boolean) => {
    inputs[`${E}.code`] = ira && next() < 0.25 ? "simple_S" : "early_1";
    if (next() >= 0.5) return;
    const list = ira ? IRA_EXCEPTIONS : PLAN_EXCEPTIONS;
    const exc = first !== null && list.includes(first) && next() < 0.5 ? first : pick(list);
    first = exc;
    const taxable = Math.max(0, Number(inputs[`${E}.box1`]) - Number(inputs[`${E}.rollover`] ?? 0));
    const amount = exc === "e09" ? between(200_000, 1_200_000) : exc === "e19" ? between(100_000, 900_000)
      : exc === "e22" ? between(200_000, 1_400_000) : exc === "e23" ? between(20_000, 200_000)
      : next() < 0.6 ? taxable : between(0, taxable);
    Object.assign(inputs, { [`${E}.exception`]: exc, [`${E}.exc_amount`]: amount });
    if (exc === "e09" && next() < 0.4) inputs[`${P}.x_prior09`] = between(1, 1_000_000);
    if (exc === "e19") inputs[`${P}.x_births`] = next() < 0.8 ? 1 : 2;
  };
  for (const e of chosen) {
    const E = `${T}.retirement[${e}]`;
    early(T, E, inputs[`${E}.account`] === "traditional_ira");
  }
  if (inputs["f1040.status"] === "mfj" && next() < 0.3) {
    const S = "person[spouse]", E = `${S}.retirement[r1]`;
    inputs[`$retirement@${S}`] = ["r1"];
    for (const [k, v] of Object.entries(RETIREMENT_FIELDS)) inputs[`${E}.${k}`] = v;
    Object.assign(inputs, { [`${E}.box1`]: between(50_000, 3_000_000), [`${E}.early_screen`]: false,
      [`${E}.exception`]: "none", [`${E}.exc_amount`]: 0 });
    first = null;
    early(S, E, true);
  }
}

/** Forms 1095-A on about one return in seven, from the same derived stream: most with full-year coverage and the same
 * columns A and B every month, the rest month by month (coverage starting during the year, a column B that changes);
 * two forms sometimes, from one state or from two. The screens are No; the poverty table and the Marketplace's
 * below-100% estimate vary. Claimed dependents are not required to file. */
function putPtc(inputs: Inputs, stream: number): void {
  const next = derivedStream(stream, "ptc");
  const between = (lo: number, hi: number) => lo + Math.floor(next() * (hi - lo + 1));
  Object.assign(inputs, { "f8962.shared_policy": false, "f8962.divorced_enrolled": false, "f8962.married_this_year": false, "f8962.other_coverage": false, "f8962.mec_job_enrolled": false, "f8962.job_offer": false, "f8962.mec_job_affordable": false, "f8962.mec_government": false, "f8962.mec_other": false, "f8962.hra": false, "f8962.not_lawful": false, "f8962.incarcerated": false, "f8962.no_family": false, "f8962.medicaid_reversed": false, "f8962.unpaid": false, "f8962.a_zero_paid": false, "f8962.midmonth_start": false, "f8962.premium_refunded": false, "f8962.same_state_counted": false, "f8962.alien_below": false,
    "f8962.estimate_100": next() < 0.7, "f8962.fpl_table": next() < 0.9 ? "contiguous" : next() < 0.5 ? "alaska" : "hawaii" });
  for (const k of (inputs["$dependent"] as string[] | undefined) ?? []) Object.assign(inputs, { [`dependent[${k}].ptc_files`]: false, [`dependent[${k}].ptc_magi`]: 0 });
  if (next() >= 0.15) { inputs["$f1095a"] = []; return; }
  const n = next() < 0.8 ? 1 : 2;
  const twoStates = next() < 0.3;
  const keys = Array.from({ length: n }, (_, i) => `form_${i + 1}`);
  inputs["$f1095a"] = keys;
  // Two forms from one state either follow one another (the first ends when the second starts; both are counted, since
  // no month has two forms) or the second covers only months the first covers (only the first is counted).
  const sequential = n === 2 && !twoStates && next() < 0.4;
  const cut = between(1, 11);
  let firstStart = 0;
  keys.forEach((key, i) => {
    const E = `f1095a[${key}]`;
    const uniform = !sequential && next() < 0.7 && !(i === 1 && !twoStates && firstStart > 0);
    const a = between(15_000, 150_000), b = between(15_000, 120_000);
    Object.assign(inputs, { [`${E}.same_months`]: uniform, [`${E}.b_blank`]: false, [`${E}.b_changed`]: false, [`${E}.b_doubt`]: false, [`${E}.b_fixed_same`]: uniform });
    inputs[`${E}.void`] = false;
    inputs[`${E}.b_counted`] = i === 0 || twoStates || sequential;
    // Both the uniform answers and the monthly amounts are filled, agreeing with each other, so every line of the entry is
    // computed whichever route the form takes (the interview asks only one set).
    if (uniform) {
      const c = Math.min(b, between(0, b));
      Object.assign(inputs, { [`${E}.mo_a`]: a, [`${E}.mo_b`]: b, [`${E}.c_total`]: 12 * c });
      MONTHS.forEach((m) => Object.assign(inputs, { [`${E}.in_a_${m}`]: a, [`${E}.in_b_${m}`]: b, [`${E}.in_c_${m}`]: c }));
    } else {
      const nested = i === 1 && !twoStates && !sequential;
      const start = sequential ? (i === 0 ? 0 : cut) : between(nested ? firstStart : 0, 11);
      const end = sequential && i === 0 ? cut - 1 : 11;
      if (i === 0) firstStart = start;
      const bChange = between(start, 11), b2 = between(15_000, 120_000);
      let cTotal = 0;
      MONTHS.forEach((m, k) => {
        const on = k >= start && k <= end;
        const bm = !on ? 0 : k >= bChange ? b2 : b;
        const cm = on ? between(0, bm) : 0; cTotal += cm;
        Object.assign(inputs, { [`${E}.in_a_${m}`]: on ? a : 0, [`${E}.in_b_${m}`]: bm, [`${E}.in_c_${m}`]: cm });
      });
      Object.assign(inputs, { [`${E}.mo_a`]: a, [`${E}.mo_b`]: b, [`${E}.c_total`]: cTotal });
    }
  });
}

/** A deterministic stream from the return's own drawn seed (`Spec.stream`) and a salt naming its use, so the answers
 * taken from it vary without further draws from the random stream, and do not depend on the ids or values of the
 * return's inputs: adding or renaming an input does not redraw them. */
function derivedStream(stream: number, salt: string): () => number {
  let h = 2166136261 >>> 0;
  for (const c of `${salt}:${stream}`) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0;
  return () => { h = (h + 0x6d2b79f5) >>> 0; let x = Math.imul(h ^ (h >>> 15), 1 | h); x ^= x + Math.imul(x ^ (x >>> 7), 61 | x); return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
}

/** The 2024 figures behind a capital loss carryover (`sd.carryover` drawn true) and a Form 4952 carryforward
 * (`f4952.carryover` drawn true): a 2024 Schedule D whose line 16 is a loss, line 21 the smaller of that loss and
 * $3,000, and 2024 taxable income that is sometimes negative, so every branch of the worksheet is reached. */
function putCarryovers(inputs: Inputs, stream: number): void {
  const next = derivedStream(stream, "carryover");
  const between = (lo: number, hi: number) => lo + Math.floor(next() * (hi - lo + 1));
  inputs["clcw.spouse_screen"] = false;
  inputs["f8960.prior_2i"] = false;
  if (inputs["sd.carryover"] === true) {
    let st = next() < 0.6 ? -between(1, 3_000_000) : between(0, 1_500_000);
    const lt = next() < 0.6 ? -between(1, 3_000_000) : between(0, 1_500_000);
    if (st + lt >= 0) st = -(lt + between(1, 1_000_000));
    const income = next() < 0.25 ? between(-1_000_000, 1_500_000) : between(1_500_001, 20_000_000);
    Object.assign(inputs, { "clcw.prior_sd7": st, "clcw.prior_sd15": lt, "clcw.prior_sd21": Math.min(300_000, -(st + lt)),
      "clcw.prior_11": income, "clcw.prior_14": between(1_460_000, 3_000_000) });
  } else {
    Object.assign(inputs, { "clcw.prior_sd7": 0, "clcw.prior_sd15": 0, "clcw.prior_sd21": 0, "clcw.prior_11": 0, "clcw.prior_14": 0 });
  }
  inputs["f4952.prior_7"] = inputs["f4952.carryover"] === true ? between(1, 2_000_000) : 0;
}

/** A deterministic corpus of n generated returns. */
export function sampleReturns(data: CanonicalData, n: number, seed: number, draws: Draws = "stream"): Inputs[] {
  return fc.sample(returnArbitrary(data, draws), { seed, numRuns: n });
}

// The answer to each New York screening question under which Form IT-201 is computed (a full-year New York State and
// City resident, with nothing the tool refuses); the other answer reaches a refusal or a part the tool does not
// compute. Every Bool input of the New York documents must be listed.
const NY_IN_SCOPE: Record<string, boolean> = {
  state_resident: true, city_resident: true, spouse_resident: true, prior_full_year: true,
  special_accrual: false, yonkers: false, decedent: false, active_duty: false, moved_in: false, moved_out: false,
  bab: false, abroad: false, installment: false, public_job: false, ny_529: false, gov_pension_other: false,
  spouse_itemizes: false, use_tax_exact: false, apply_any: false,
  // est_any: in scope either way; true, so the estimated payment amount is drawn as it was when line 75 was an input.
  est_any: true, item_c: false, inflation_check: false,
  out_of_state_bond_interest: false, "414h": false, "529_nonqualified": false, it225: false, gov_pension: false,
  us_obligation_interest: false, pension_exclusion: false, "529_owner": false, itemize: false, resident_credit: false,
  other_credits: false, other_taxes: false, city_credits: false, mctmt: false, bought_untaxed: false, use_tax_dmv_only: false, use_tax_st141: false,
  contributions: false, dependent_care: false, noncustodial: false, real_property_credit: false, college_tuition: false,
  other_withholding: false, foreign_no_w2: false, refund_529: false, late_penalty: false, prior_agi_high: false, abode_part_year: false,
  est_late: false, alimony_later: false, nyc_flex: false, prior_168k: false, railroad_uc: false, spouse_cannot_sign: false,
  suv_carryover: false,
};

/** Whole returns with New York answers: a generated federal return (returnArbitrary over the federal documents, so
 * its random stream is the federal one) and, drawn after it, the answers of the New York documents. Most returns
 * answer every screening question in scope; the rest answer each one the other way one time in twenty-five. Every
 * other New York root input is drawn (the overpayment applied to next year's estimated tax rarely nonzero), and each
 * top-level New York collection has one entry per federal Form W-2, up to four, its amounts drawn, Yonkers
 * withholding rarely nonzero. */
export function nyReturnArbitrary(all: CanonicalData, draws: Draws = "stream"): fc.Arbitrary<Inputs> {
  const isNy = (id: string) => id.startsWith("ny_");
  const federal = { ...all, forms: all.forms.filter((d) => !isNy(d.id)), defs: all.defs.filter((d) => !isNy(d.id)) };
  const nyForms = all.forms.filter((d) => isNy(d.id));
  const inputLines = (d: FormDoc) => d.lines.filter((l) => l.expr.op === "input");
  const roots = nyForms.filter((d) => !d.collection).flatMap(inputLines);
  const collections = nyForms.filter((d) => d.collection);
  if (collections.some((d) => d.collection!.parent)) throw new Error("nyReturnArbitrary: a nested New York collection is not generated");
  const draw = (l: Line): fc.Arbitrary<number | boolean | string> => {
    if (l.type === "Bool") {
      const v = NY_IN_SCOPE[l.id.slice(l.id.lastIndexOf(".") + 1)];
      if (v === undefined) throw new Error(`nyReturnArbitrary: no in-scope answer for ${l.id}`);
      return fc.constant(v);
    }
    if (l.type.startsWith("Enum(")) return fc.constantFrom(...all.params.enums[l.type.slice(5, -1)]!.values);
    return /yonkers|line79/.test(l.id) ? rareMoney(500_000, 4) : money(2_000_000);
  };
  const entry = fc.record(Object.fromEntries(collections.flatMap(inputLines).map((l) => [l.id, draw(l)])));
  const answers = fc.record({
    clean: rareTrue(60),
    flips: fc.record(Object.fromEntries(roots.filter((l) => l.type === "Bool").map((l) => [l.id, rareTrue(4)]))),
    roots: fc.record(Object.fromEntries(roots.map((l) => [l.id, draw(l)]))),
    entries: fc.array(entry, { minLength: 4, maxLength: 4 }),
  });
  // Keyed (Draws): each New York answer from the return's own seed and the input's id (the entry's position in the key),
  // with the chances and amounts drawn above.
  const keyedDraw = (stream: number, l: Line, key: string): number | boolean | string => {
    if (l.type === "Bool") return NY_IN_SCOPE[l.id.slice(l.id.lastIndexOf(".") + 1)]!; // checked by draw, above
    if (l.type.startsWith("Enum(")) { const v = all.params.enums[l.type.slice(5, -1)]!.values; return v[Math.floor(keyedUnit(stream, key) * v.length)]!; }
    return /yonkers|line79/.test(l.id) ? keyedRareMoney(stream, key, 500_000, 4) : keyedMoney(stream, key, 2_000_000);
  };
  const keyedAnswers = fc.record({ clean: rareTrue(60), stream: fc.noBias(fc.nat({ max: 0x7fffffff })) }).map(({ clean, stream }) => ({
    clean,
    flips: Object.fromEntries(roots.filter((l) => l.type === "Bool").map((l) => [l.id, keyedTrue(stream, `ny.flip:${l.id}`, 4)])),
    roots: Object.fromEntries(roots.map((l) => [l.id, keyedDraw(stream, l, `ny:${l.id}`)])),
    entries: Array.from({ length: 4 }, (_, i) => Object.fromEntries(collections.flatMap(inputLines).map((l) => [l.id, keyedDraw(stream, l, `ny:${l.id}#${i}`)]))),
  }));
  return fc.tuple(returnArbitrary(federal, draws), draws === "keyed" ? keyedAnswers : answers).map(([inputs, ny]) => {
    const out: Inputs = { ...inputs };
    for (const [id, v] of Object.entries(ny.roots)) out[id] = typeof v === "boolean" && !ny.clean && ny.flips[id] ? !v : v;
    const w2s = Object.entries(inputs).filter(([k, v]) => k.startsWith("$w2@") && Array.isArray(v)).reduce((n, [, v]) => n + (v as string[]).length, 0);
    for (const doc of collections) {
      const keys = Array.from({ length: Math.min(w2s, ny.entries.length) }, (_, i) => `w${i}`);
      out[`$${doc.id}`] = keys;
      keys.forEach((k, i) => {
        for (const l of inputLines(doc)) out[`${doc.id}[${k}].${l.id.slice(doc.id.length + 1)}`] = ny.entries[i]![l.id]!;
      });
    }
    return out;
  });
}

// The corpus of generated returns that the properties check (properties.ts) and the comparison with the Lean
// evaluator (compare.ts) share: both take its seed, its size and its returns from here, so the branch coverage the
// properties report lists is the coverage of the returns the comparison compares. PROPERTY_RUNS sets the size for a
// run of either command; each report states the seed and the number of returns it used.
export const CORPUS_SEED = 7;
export const CORPUS_SIZE = corpusSize(process.env["PROPERTY_RUNS"]);

function corpusSize(set: string | undefined): number {
  if (set === undefined) return 400;
  if (!/^[1-9][0-9]*$/.test(set)) throw new Error(`PROPERTY_RUNS: expected a whole number of returns, one or more, got '${set}'`);
  return Number(set);
}

/** The data without the New York documents. */
export function federalDocuments(all: CanonicalData): CanonicalData {
  const isNy = (d: FormDoc) => d.id.startsWith("ny_");
  return { ...all, forms: all.forms.filter((d) => !isNy(d)), defs: all.defs.filter((d) => !isNy(d)) };
}

/** The shared corpus: federal returns (the inputs of the federal documents only) or, with `ny`, the same federal
 * returns each with the answers of the New York documents (nyReturnArbitrary). */
export function corpusReturns(all: CanonicalData, ny: boolean): Inputs[] {
  if (ny) return fc.sample(nyReturnArbitrary(all), { seed: CORPUS_SEED, numRuns: CORPUS_SIZE });
  return sampleReturns(federalDocuments(all), CORPUS_SIZE, CORPUS_SEED);
}
