**2. System Prototype, Feature Extraction and Tool Evaluation**

> **2.1 Role of the prototype in the research design**

This chapter presents the prototype, HabbitSentry, as the
feature-extraction tool of the research and validates it as a measuring
instrument. The prototype instruments a personal computer, derives a
fixed set of behavioural security features from local configuration and
metadata, and records them as structured, privacy-preserving
observations. A rule-based engine turns those features into findings and
a hygiene score and serves as an interpretable baseline against which a
later model can be compared. This milestone has one purpose: to show
that the tool extracts the intended features correctly. The research
that follows uses the validated tool to collect real feature vectors
from consenting machines and to train an artificial-intelligence model
that ranks personalised upskilling recommendations. Figure 2 places the
two stages on one pipeline.

The separation between the two stages matters and is easy to blur, so it
is stated plainly here. This milestone is instrument validation: it does
not gather a training dataset, it checks that the extraction logic is
correct using controlled environments with known ground truth. The next
stage, set out in Section 2.7, is data collection for the model and
model development: it uses the validated tool to gather real feature
vectors from consenting machines and trains the recommendation model on
them. Validating the instrument is the precondition for that collection,
because a dataset built from an unverified tool would carry its
measurement errors into the model.

![](media/image1.png){width="6.3in" height="2.3358781714785652in"}

**Fig. 2.** Research pipeline: this milestone builds and validates the
feature-extraction tool with its interpretable baseline; the next stage
uses the validated tool to collect real data and train the AI
recommendation model.

> **2.2 System architecture and data flow**

HabbitSentry is a single application written in Python that depends only
on the standard library, so it installs nothing and contacts no network
service. Execution follows four stages: collect, extract, infer and
report. Collection and extraction read raw configuration and metadata
from the operating system, the installed browsers and the file system.
Inference applies the rule set. Reporting writes a structured result
containing per-domain scores, a list of findings and a draft upskilling
plan.

The privilege model is explicit. Some posture checks, such as reading
BitLocker status on Windows, require administrative rights. When a value
cannot be read, the tool records it as *unknown* and lists the check
under an uncollected-checks field rather than assuming a safe default.
This tri-state handling (true, false, unknown) prevents a non-elevated
scan from reporting a missing control as a real risk, which would
inflate the false-positive rate during evaluation.

Privacy is enforced by design. Only aggregate counts and derived
findings are persisted. User names, web origins and file names are read
in memory to compute features and then discarded. Password values are
never read: the credential-store reader selects metadata columns only
and never the encrypted password field.

> **2.3 Feature extraction algorithms**

The tool extracts sixteen features across four behavioural domains. Each
feature is defined by an input, an extraction procedure and an output
value, and each is consumed by one rule. Table 1 lists the features with
their source and the rule that consumes them. The procedures below are
given as algorithms rather than source code so that the extraction
logic, not its Python implementation, is the object of study.

The indicators were not chosen arbitrarily; each follows a risk
established in the literature. Password reuse and insecure credential
storage are long-documented credential risks (Florencio and Herley,
2007; Bonneau et al., 2012); weakened browser protections such as
disabled Safe Browsing are assessed in recent configuration studies
(Radivojevic et al., 2024); and sensitive files left in exposed
locations are a recognised exposure path (Felt et al., 2012).

**Table 1.** Extracted features by domain, with their source and the
rule that consumes each one.

  -------------------------------------------------------------------------------------
  **Domain**        **Feature**       **Extraction      **Consuming rule**
                                      source**          
  ----------------- ----------------- ----------------- -------------------------------
  OS & device       Firewall state    netsh / ufw       ERR_OS_FW_DISABLED
  posture                                               

  OS & device       Disk encryption   manage-bde /      ERR_OS_DISK_UNENCRYPTED
  posture           state             lsblk             

  OS & device       Screen-lock       registry /        WARN_OS_SCREEN_TIMEOUT
  posture           timeout           gsettings         

  Browser security  Safe Browsing     Preferences /     ERR_BROWSER_SB_OFF
                    disabled (per     prefs.js          
                    profile)                            

  Browser security  Cumulative        Extensions        WARN_BROWSER_EXT_BLOAT
                    extension count   folders           

  File organisation Plaintext         filename tokens   ERR_FILE_PLAINTEXT_CRED
                    credential files                    

  File organisation Sensitive files   filename tokens   WARN_FILE_SENSITIVE_DESKTOP
                    on Desktop                          

  File organisation Sensitive files   filename tokens   WARN_FILE_SENSITIVE_DOWNLOADS
                    in Downloads                        

  File organisation Unencrypted       file extension    WARN_FILE_ARCHIVES
                    archives                            

  File organisation Folder clutter    directory listing WARN_FILE_CLUTTER
                    count                               

  Password          Credentials on    Login Data        ERR_PASS_INSECURE_TRANSIT
  management        insecure HTTP     metadata          

  Password          Reused user names Login Data        WARN_PASS_REUSE
  management        (3+ sites)        metadata          

  Password          Stale credentials Login Data        WARN_PASS_STALE
  management        (pre-2022)        metadata          

  Password          Browser-only      Login Data        WARN_BROWSER_VAULT_ONLY
  management        credential store  presence          

  Password          No password       known install     WARN_NO_PASSWORD_MANAGER
  management        manager installed paths             
  -------------------------------------------------------------------------------------

> ***2.3.1 OS and device posture***

Posture features describe controls that protect the device itself. Each
command is run with output capture and, if the command fails or the
value is unreadable, the feature is set to unknown.

**Algorithm 1. Firewall state.**

> input: os_type
>
> if os_type = Windows:
>
> out := run(\'netsh advfirewall show allprofiles\')
>
> enabled := every profile block reports State = ON
>
> else if os_type = Linux:
>
> enabled := run(\'ufw status\') contains \'Status: active\'
>
> if command failed: enabled := unknown
>
> output: firewall_enabled in {true, false, unknown}

**Algorithm 2. Disk encryption state.**

> if Windows: enabled := run(\'manage-bde -status\') contains
> \'Protection On\'
>
> if Linux: enabled := run(\'lsblk -o FSTYPE\') contains \'crypto_LUKS\'
>
> if not readable without elevation: enabled := unknown
>
> output: disk_encryption_enabled in {true, false, unknown}

**Algorithm 3. Screen-lock timeout.**

> if Windows: t := registry HKCU..ScreenSaveTimeOut (seconds)
>
> if Linux: t := gsettings org.gnome.desktop.session idle-delay
>
> output: timeout_seconds (-1 if unreadable)
>
> rule fires (WARN_OS_SCREEN_TIMEOUT) if t = 0 or t \> 900
>
> ***2.3.2 Browser security***

Browser features are collected per profile across every installed
Chromium-based browser (Chrome, Edge, Brave) and Firefox. Profiles are
discovered dynamically, so multiple browsers and multiple accounts on
one machine are all covered.

**Algorithm 4. Safe Browsing state per profile.**

> roots := installed browser data directories for os_type
>
> for each root, for each profile p matching \^(Default\|Profile N)\$:
>
> if Chromium: sb := Preferences.safebrowsing.enabled (default true)
>
> if Firefox: sb := not prefs.js overrides phishing/malware to false
>
> if sb = false: disabled_count := disabled_count + 1
>
> output: safe_browsing_disabled_profiles_count

**Algorithm 5. Cumulative extension footprint.**

> for each discovered profile p:
>
> total := total + count(subdirectories of p/Extensions)
>
> output: total_extensions_discovered
>
> rule fires (WARN_BROWSER_EXT_BLOAT) if total \>= 8
>
> ***2.3.3 File organisation***

File features describe where sensitive material is stored. Filenames in
Desktop, Downloads and Documents are tokenised (lower-cased and split on
non-alphanumeric characters) and matched against keyword sets for
sensitive and credential content; extensions are matched against an
archive set; and the file count gives a clutter measure. Only filenames
and extensions are read, never file contents.

**Algorithm 6. Sensitive and credential file classification.**

> for each file f in {Desktop, Downloads, Documents}:
>
> tokens := split(lower(name(f)), non-alphanumeric)
>
> if tokens intersect SENSITIVE_KEYWORDS: mark sensitive (tag location)
>
> if tokens intersect CREDENTIAL_KEYWORDS: mark credential file
>
> if ext(f) in {.zip,.rar,.tar,.gz,.7z}: archive_count += 1
>
> location_file_count += 1
>
> output: per-location sensitive, credential, archive and clutter counts

Token matching is deliberate: it avoids false hits such as the substring
*id* inside *video*. It also produces a known boundary, discussed in
Section 2.5.5: a filename written as a single concatenated word is one
token and is not matched.

> ***2.3.4 Password and credential store***

Credential features are derived from the browser credential store
without decrypting or reading any password. The live database is copied
first to avoid file locks, and only metadata columns are queried.

**Algorithm 7. Credential-store metadata features.**

> for each Chromium profile with a \'Login Data\' database:
>
> copy database to a temporary file (avoids live-file lock)
>
> rows := SELECT origin_url, username_value, date_created FROM logins
>
> (password_value is never selected)
>
> for each (origin, user, created) in rows:
>
> total += 1
>
> if origin starts with \'http://\': insecure_http += 1
>
> if 0 \< created \< WEBKIT_TS(2022-01-01): stale += 1
>
> map\[user\] := map\[user\] union {origin}
>
> delete temporary file
>
> reuse_usernames := count(user where \|map\[user\]\| \>= 3)
>
> output: total, insecure_http, stale, reuse_usernames

**Algorithm 8. Password-manager presence.**

> for each (name, path) in known install locations for os_type:
>
> if exists(path): detected := true; record name
>
> output: password_manager_detected (drives WARN_NO_PASSWORD_MANAGER)
>
> **2.4 Rule-based inference and scoring (interpretable baseline)**

The inference engine applies one rule per feature. Each rule produces a
finding with a stable identifier, the domain it belongs to, a severity,
a plain-language description, a recommended action and the competency
gap it reveals. Scoring is intentionally simple so that it can be
explained and reproduced by hand. Each domain begins at 100 points; a
firing rule subtracts a fixed amount by severity (critical 30, high 18,
medium 10, low 5). The four domain scores form the competency portfolio
named in the thesis title, and their mean is the overall hygiene score.
Each competency gap maps to a short learning module, which produces the
draft upskilling plan.

At this stage the upskilling plan is a fixed mapping from gap to a
generic module. It is a placeholder on purpose: it gives the data a
destination without pre-empting the model. Replacing this mapping with a
learned, ranked recommendation is the work described in Section 2.7.
Keeping the rule baseline alongside the future model is deliberate,
because an interpretable reference supports the explainability
requirement that runs through the thesis and gives a comparison point
for the model. The rule baseline is the first of several scoring
methods, and the learned model of Section 2.7 will be measured against
it on recommendation accuracy.

> **2.5 Evaluation of the data-gathering tool**
>
> ***2.5.1 Rationale***

The extraction and rule logic is deterministic: the same environment
always yields the same features and the same findings. For a
deterministic instrument the meaningful question is coverage, whether
every feature and every decision boundary is exercised by a case whose
correct outcome is known in advance, rather than performance on a large
random sample. Real personal data could not be used, because the privacy
commitment forbids collecting other people\'s credentials and documents,
and even with consent raw data would not provide the exact ground truth
a correctness measure needs. The evaluation therefore uses controlled
environments with synthetic, known-correct contents.

The ground truth for the true-or-false comparison is therefore defined
by construction: the expected findings of each environment are known
before the scan, so the output can be checked directly against them.

> ***2.5.2 Controlled environments***

Fifteen distinct environments were configured, each targeting specific
features, including boundary cases just above and below a threshold and
two controls that must yield no finding. Eleven exercise the file,
browser and password domains and run on both operating systems; the
remaining four exercise device posture, which is system-wide, and run on
Windows 11 and Ubuntu with administrative rights. Non-posture
environments are isolated by overriding the home location so the tool
reads only seeded artefacts. Table 2 lists the environments. The set
spans two operating systems and the full rule base, which is the breadth
that a single real machine could not provide.

**Table 2.** Controlled environments used to validate feature
extraction.

  -----------------------------------------------------------------------
  **Environment**   **Domain          **Configured      **Expected
                    exercised**       condition**       findings**
  ----------------- ----------------- ----------------- -----------------
  hardened          File / Browser    Clean baseline,   0
                                      no risky          
                                      artefacts         

  files_highrisk    File organisation Credential +      4
                                      sensitive files   
                                      exposed           

  files_precision   File organisation Decoy names       0
                                      (false-positive   
                                      control)          

  files_recall      File organisation Sensitive file,   1
                                      concatenated name 

  files_clutter     File organisation 101 files on the  1
                                      Desktop           

  browser_sb        Browser security  Safe Browsing     1
                                      disabled in a     
                                      profile           

  browser_ext7      Browser security  Seven extensions  0
                                      (below threshold) 

  browser_ext8      Browser security  Eight extensions  1
                                      (at threshold)    

  pass_highrisk     Password          Insecure, reused  5
                    management        and stale         
                                      credentials       

  pass_reuse2       Password          User name on two  2
                    management        sites (below      
                                      threshold)        

  pass_reuse3       Password          User name on      3
                    management        three sites (at   
                                      threshold)        

  os_fw_off         OS & device       Host firewall     2
                    posture           disabled          

  os_lock_off       OS & device       Automatic screen  2
                    posture           lock disabled     

  os_lock_900       OS & device       Screen lock at    1
                    posture           900 s (at         
                                      boundary)         

  os_lock_901       OS & device       Screen lock at    2
                    posture           901 s (above      
                                      boundary)         
  -----------------------------------------------------------------------

> ***2.5.3 Metrics***

Tool accuracy is measured as extraction correctness. A true positive is
an expected finding the tool produces; a false positive is a finding
with no configured cause; a false negative is an expected finding the
tool misses. Precision and recall are reported per domain, because the
domains use independent logic, and pooled for an overall figure.

> ***2.5.4 Results***

On the fifteen Windows environments the tool produced 24 true positives,
no false positives and one false negative, giving precision 1.00 and
recall 0.96. On Ubuntu the file, browser and password environments
reproduced the same outcome, with precision 1.00 and recall 0.94. The
single miss is identical on both systems. Table 3 reports the per-domain
figures.

**Table 3.** Feature-extraction accuracy by domain and platform.

  -----------------------------------------------------------------------
  **Domain**        **Windows P / R** **Ubuntu P / R**  **TP / FP / FN**
  ----------------- ----------------- ----------------- -----------------
  OS & device       1.00 / 1.00       not run           7 / 0 / 0
  posture                                               

  Browser security  1.00 / 1.00       1.00 / 1.00       2 / 0 / 0

  File organisation 1.00 / 0.83       1.00 / 0.83       5 / 0 / 1

  Password          1.00 / 1.00       1.00 / 1.00       10 / 0 / 0
  management                                            

  Overall           1.00 / 0.96       1.00 / 0.94       24 / 0 / 1
  -----------------------------------------------------------------------

> ***2.5.5 The recall miss and its fix***

The single false negative is the *files_recall* environment, where a
sensitive document is named as one concatenated word. Because
classification matches whole filename tokens (Algorithm 6), a one-token
name is not matched. The behaviour is a property of the chosen matching
rule, not a coding error, and it reproduces identically on both
operating systems, which is why it is reported as a documented
limitation. The fix is bounded: add dictionary-based splitting of
concatenated tokens, or a constrained substring match, then re-validate
the same environment. Until then the limitation sets a known floor on
file-domain recall and is carried explicitly into the planning of the
next stage.

> **2.6 Threats to validity**

Construct validity rests on synthetic environments. They give exact
ground truth but cannot capture every real naming or configuration
pattern, which is the source of the one miss. Internal validity is
strong because the instrument is deterministic and every boundary is
tested. External validity is limited: controlled environments establish
that extraction is correct, not how findings distribute across a real
population. One distinction is central to the next stage: this
evaluation measures extraction accuracy, the correctness of the
collected data, and not recommendation accuracy, which the model in
Section 2.7 will measure separately.

Two aspects of the scoring are provisional and are noted as limitations.
The severity weights (critical 30, high 18, medium 10, low 5) are an
ordered design choice that has not yet been calibrated against expert
judgement or outcome data. The fixed thresholds are the second: under a
strict cut-off, 900 and 901 seconds receive different outcomes although
they are almost identical, while 901 and 1000000 seconds receive the
same outcome although they are very different. A more faithful design
would replace strict thresholds with normalised ratios, mapping a
meaningful range, for example 60 to 3600 seconds, onto a 0 to 1 scale,
so that 120, 900, 901 and 1000000 seconds score about 0.02, 0.24, 0.24
and 1.00. Calibrating the weights and adopting ratio-based scoring are
planned refinements of the scoring engine.

> **2.7 Towards an AI-based recommendation model**

The prototype turns each scanned environment into a structured feature
vector: the sixteen features of Section 2.3 together with the derived
severities and domain scores. Collected across several consenting
machines and accounts, these vectors form a dataset in which each record
describes one user\'s security posture. That dataset is the input to the
planned model. Gathering it is the first task of the next stage, which
the validated tool now makes possible; the present milestone does not
collect it.

The planned contribution is a model that consumes these features to
produce a personalised, ranked upskilling plan, replacing the fixed
mapping of Section 2.4. Given a small dataset and an explainability
requirement, the design uses gradient-boosted decision trees (for
example LightGBM) with a learning-to-rank objective rather than a
black-box network. Tree ensembles work with modest data, fit the
count-and-category features without heavy preprocessing, and expose
per-feature importance, so the user can see why a resource was ranked
first. The training unit is the (finding, candidate resource) pair: each
pair is described by the user posture features, the finding severity and
the resource attributes, and is given a relevance label by an expert.
Validation is by *recommendation accuracy*: ranking measures such as
Precision@k and nDCG@k against the expert labels, and a
clarity-and-usefulness rating from a small expert or user study, with
the rule baseline of Section 2.4 as the comparison. This is the
final-prototype validation the recommendation half of the thesis
requires, and it is distinct from the extraction accuracy established in
this chapter.

Two design choices keep the model focused and explainable. First, topic
filtering precedes ranking: each finding carries a known competency gap,
so only resources tagged with that topic enter the candidate set, and
the model never has to judge whether a resource is on-topic. Its task is
the harder one of ordering genuinely relevant resources by fit. Second,
the user\'s experience level is approximated by proxy features already
present in the scan, such as whether a password manager is installed and
how many protective controls are in place, so the same finding can
surface a beginner-friendly resource for one user and an advanced one
for another. The severity rules of Section 2.4 order the findings
themselves, while the model orders the resources within each finding.
This division keeps the interpretable rule layer in charge of
prioritisation and uses the learned model only where ranking by fit adds
value.

The next stage also widens what is measured, from settings to behaviour.
A behaviour-logging module would record how security-relevant actions
change over time, capturing signals a single snapshot cannot.
File-structure assessment would move beyond counting files on the
Desktop to richer features such as clustering of file content within
folders, folder organisation, and similarity between file titles, which
describe how a user actually manages information. These features enlarge
the input to the same ranking model.

Validation of the recommendations would involve several consenting
users. After the tool has collected data for a period, each user would
complete a short self-assessment of their cybersecurity knowledge and
habits. The gaps identified by this survey would be compared with the
gaps and recommendations produced by the scan, to test whether the
system identifies the same weaknesses and whether users find the
recommendations applicable in daily life. This measures
risk-identification and recommendation accuracy, not only the extraction
accuracy established in this chapter.

To convey the complexity of the data handled, a later revision will also
report descriptive statistics of the collected feature vectors, such as
the range and distribution of values in each domain, so that the scale
of the extraction task is visible alongside its accuracy.

> **2.8 Summary**

This chapter delivered and evaluated the measurement instrument of the
research. HabbitSentry extracts sixteen behavioural features across four
domains using local-only, privacy-preserving procedures, each defined as
an explicit algorithm and consumed by one interpretable rule. Across
fifteen controlled environments on two operating systems the tool
reached an extraction accuracy of precision 1.00 and recall between 0.94
and 0.96, with one documented and bounded miss. The validated tool is
what the next stage will use to collect real feature vectors and train
an interpretable AI model, gradient-boosted decision trees, that ranks
personalised upskilling recommendations and is validated by
recommendation accuracy. The present milestone establishes that the tool
measures correctly; the next collects the real data, trains the model,
and establishes that the recommendations built on it are good.
