[Sebastian Guo](https://github.com/SebGuo) &nbsp; / &nbsp; **A06** &nbsp; / &nbsp; Customer analytics &nbsp; / &nbsp; [Case study](https://sebguo.github.io/cases/a06/) · [Portfolio](https://sebguo.github.io/)

# Customer Retention & Churn Analytics

**Prioritising outreach, testing campaign economics and sizing a controlled pilot**

**[Live dashboard ↗](https://sebguo.github.io/customer-retention-analytics/)** · [All UPF cases](https://sebguo.github.io/upf-business-analytics/) · [Risk ranking](results/targeting.csv) · [Pilot sizes](results/pilot.csv) · [SQL model](sql/economics.sql)

If the retention team can review one account in five, how much churn will it see and what must an intervention achieve to pay for itself?

**UPF-BSM · Practical Data Science, Labs 1 and 8** · 7,043 accounts · 1,409 held out · Python, scikit-learn and SQL

![Retention pilot and risk ranking](preview.png)

## Executive summary

**Test an offer in a fresh high-risk cohort before committing a campaign budget.** The top fifth of the held-out ranking contains 186 of 374 observed churn events. The sample has no records of treatment assignment, so the incremental response to outreach remains unknown.

| Evidence | Decision | What would change it |
|---|---|---|
| The top 282 accounts contain 49.73% of churn events. A random group of 282 would contain 74.85 on average. | Use the ranking to define a pilot pool. | Lower risk concentration in a later cohort would weaken this case. |
| At €4 per contact and €100 contribution per incremental save, break-even requires a 4 percentage point absolute reduction in churn. | Predefine the commercial threshold alongside the statistical test. | Reward and servicing costs, customer value or response heterogeneity alter that threshold. |
| Detecting a 10% relative reduction at this baseline needs approximately 844 accounts per arm. | Recruit across eligible cohorts. The 282 historical examples are too few. | Recalculate with an up-to-date control rate and allowance for missing outcomes. |

## Business context and data sources

The [IBM Telco Customer Churn dataset](https://github.com/IBM/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv) was used in the UPF-BSM data exploration and neural network labs. The classroom baseline is reproduced from the supplied local copy. The service-only model, risk bands, SQL, outreach scenarios and experimental design are independent extensions. All costs and treatment effects are illustrative.

The split uses 5,634 training accounts and 1,409 held-out accounts, stratified by churn with seed 42. The script checks blank total charges against zero tenure, drops identifiers, encodes categories and scales inputs with training statistics. The service model excludes gender, senior status, partner and dependant fields. Other features can still encode group differences. Validate eligibility and outcomes by relevant groups before deployment.

## Prediction and calibration

| Model | ROC AUC | Accuracy at 0.5 | Average precision | Brier score |
|---|---:|---:|---:|---:|
| Lab logistic regression | 0.8418 | 0.8070 | 0.6324 | 0.1382 |
| Lab neural network, 20 hidden units | 0.8350 | 0.7835 | 0.6212 | 0.1422 |
| Service logistic regression | 0.8412 | 0.7970 | 0.6333 | 0.1384 |

ROC AUC measures ranking. The Brier score measures probability error, with smaller values preferred. The neural network reached its 200-iteration cap before convergence. The comparison only describes the configurations tested on one random split.

The service model ranks the outreach pool. In the 20–30% risk slice, its mean prediction is 47.35% and observed churn is 40.43%. Review current calibration before using scores to forecast spending. The [calibration table](results/calibration.csv) uses separate deciles. The [queue table](results/targeting.csv) uses overlapping cumulative cutoffs.

## Campaign economics

The dashboard replays 20 queue cutoffs against five effect assumptions, three contact costs and three values per incremental save. It treats historical churn as the planning control rate and applies the same assumed relative reduction to ranked and random groups.

For the top fifth, a **hypothetical** 10% relative reduction changes churn from 65.96% to 59.36%. Contacting all 282 accounts would cost €1,128 and imply 18.6 incremental saves. At €100 each, the illustrative net contribution is €732. At zero effect the result is a €1,128 loss. The actual number saved is unknown.

- Net contribution = incremental saves × contribution per save − contacts × all-in contact cost.
- Break-even absolute reduction = contact cost / contribution per incremental save. The default 4 percentage points equal a 6.06% relative reduction at the historical baseline.
- Include offer and servicing costs once. The displayed value assumes every selected account is contacted. A trial spends only on the treatment arm.

## Pilot design

1. Define a new eligible cohort before scoring and freeze account features at the decision date. Exclude prior cancellations, opt-outs and conflicting campaigns.
2. Randomise eligible accounts equally within risk bands to an offer or business as usual. Predefine a fixed outcome window, such as 30 days, and use the same definition in both arms.
3. Compare churn by assigned arm. Report absolute differences and confidence intervals, incremental contribution, complaints and opt-outs. A positive point estimate alone does not establish a profitable effect.
4. [Sample-size calculations](build.py) use the normal approximation for two independent proportions, two-sided 5% significance and 80% power, with no attrition or repeated testing adjustment. They target a difference from zero. Testing a benefit above the commercial threshold requires a separate design.

## Reproduce

Open the downloaded **index.html** directly in a browser. Rebuild the decision tables with Python 3.12 from the supplied aggregate risk bands.

~~~sh
python -m pip install -r requirements.txt
python build.py
python -m unittest -v
~~~

For a full refit, use the course CSV in a private folder. The training script exports only group statistics and model scores. No contact list is generated.

~~~sh
python -m pip install -r training-requirements.txt
python train.py /path/to/telco_churn.csv
python build.py
python -m unittest -v
~~~

---

Personal portfolio by Sebastian Guo · MSc in Management, Business Analytics · UPF Barcelona School of Management. The school mark identifies the academic context. This is an independent presentation of the work.


### Try the analysis

[Watch a 30-second example](https://sebguo.github.io/agent-skills/media/growth-autopsy-pro.mp4) · [Separate audience mix from conversion changes on Agensi](https://www.agensi.io/r/SEBASTIANXYGUO?to=/skills/growth-autopsy-pro&utm_source=gh_a06_en_growth1)

I sell these tools and may earn a commission on qualifying purchases through my Agensi links.
