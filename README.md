# SpanPlan

**How many characters should a speculative decoder guess before asking the target model to check them?**

A single quote illustrates the problem. Both methods below generate the same 81-character JSON in 15 target calls. They do very different amounts of work.

| Method | First guess | First mismatch | Rows discarded over the whole quote |
| --- | --- | --- | ---: |
| Fixed, k = 15 | `{"ref":"2385","` | First digit | 146 |
| SpanPlan, initially k = 9 | `{"ref":"2` | First digit | 17 |

The target chooses `0`. Both methods keep the first eight characters and append that correction. SpanPlan uses a table of draft lengths computed by dynamic programming, with one entry per output position. The two methods share the same draft tokens and the same trained Transformer.

[Technical note](docs/SpanPlan.pdf) · [Raw timings](results/timings.csv) · [Planner](spanplan/planning.py)

## Run it

Use Python 3.10–3.13 and NumPy. The measured run used Python 3.12.16 and NumPy 2.3.5. From the repository root on macOS or Linux, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
python -m unittest discover -s tests -v
python -m spanplan.demo
python -m spanplan.audit
```

The weights and example schedule are included. Once NumPy is installed, inference, training and evaluation run offline on a CPU. The demo should end with `Exact greedy match: True | Correct quote: True`. The audit independently reconstructs the policy and counters from the stored traces and recalculates the summary. It cannot authenticate a wall-clock measurement. Run the benchmark to time your own machine.

Open [docs/index.html](docs/index.html) **locally** in a browser for an interactive replay of three saved quotes. Use the slider to inspect each verification call, or switch to Benchmark for the two evaluation groups. The viewer reads the adjacent `data.js` and runs no model. Regenerate it from the bundled checkpoint and results with `python -m spanplan.export`.

### Change the input

```bash
python -m spanplan.demo --prompt 'B|ORB|A|99999|99|8994>'
```

A prompt consists of the venue (N or B), a synthetic symbol (KAV, RGT, ZXM, PEN, TUL, IND, WAV or ORB), side (B or A), five-digit price in paise (10000–99999), size (10–99) and four-digit reference. Separate fields with pipes and end with `>`. Quote the entire prompt in the shell. Add `--json` to inspect the full trace.

For the default input `N|RGT|B|24735|80|0421>`, the target generates

```json
{"ref":"0421","symbol":"RGT","side":"BID","price":247.35,"size":80,"venue":"NSE"}
```

The reference formatter supplies training labels and evaluation answers. It is never used to propose or verify tokens. A normal formatter would be the right tool to convert these messages in a real feed. This experiment uses them as a controlled source of predictable runs and variable digits.

## Measurements

Single-request latency in milliseconds on a Linux x86-64 AMD EPYC 9V74 CPU with one OpenBLAS thread. Each cell summarises 128 prompt medians from five interleaved repetitions. Calls and discarded prediction rows are means for the varied group, excluding the shared prefill step.

| Policy | Varied p50 | Varied p95 | Shifted p50 | Shifted p95 | Calls | Discarded rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cached greedy | 11.84 | 14.77 | 12.10 | 15.98 | 81.0 | 0.0 |
| Fixed 24 | 3.96 | 5.58 | 3.99 | 5.50 | 15.2 | 271.3 |
| Tuned fixed 15 | 3.55 | 4.86 | 3.44 | 4.89 | 15.6 | 161.5 |
| 80% agreement | 3.40 | 4.46 | 3.43 | 4.81 | 19.0 | 0.0 |
| **SpanPlan** | **3.23** | **4.41** | **3.37** | **4.65** | **15.9** | **33.4** |

All 256 test outputs matched the independent greedy implementation and the expected JSON exactly. The 128 calibration prompts and 256 evaluation prompts were distinct and absent from the training set for this run. These are synthetic inputs to a small model. The timings include cache allocation, prefill and decoding. They exclude loading weights, training, calibration and parsing the string prompt.

- **Varied quotes** draw fields independently. The median paired speedup was 3.70× over greedy (95% bootstrap interval 3.55–3.87×), 1.09× over tuned fixed (1.06–1.13×) and 1.07× over the agreement rule (1.02–1.14×). Most of the improvement comes from block verification itself.
- **Shifted quotes** use ORB, ASK, BSE, 999.99 and size 99 with probability 0.85, keeping the reference variable. The schedule stays frozen. Speed relative to tuned fixed was 1.01× (0.98–1.04×). The interval includes a tie.
- **Setup cost** was 0.63 s for profiling, 1.57 s for 128 greedy calibration requests and 0.018 s for fitting, including the fixed sweep. Against greedy, total setup breaks even after about 253 varied requests using the mean of per-prompt median savings. For occasional single requests, a saved schedule is useful.
- **Uncertainty** uses 3,000 paired bootstrap resamples of prompts. Each ratio divides the baseline's median for a prompt by the candidate's median for that prompt, then takes the median across prompts. A ratio of table medians can differ. Intervals capture prompt variation within one run, not variation across training seeds or machines.

### Reproduce or change the experiment

```bash
python -m spanplan.bench --n 128 --calibration 128 --repeat 5 --seed 4217 --out runs/full
python -m spanplan.audit runs/full
python -m spanplan.demo --plan runs/full/plan.json
python -m spanplan.bench --n 24 --repeat 3 --max-k 8 --out runs/cap8
```

Each benchmark profiles the local CPU again. The fixed width, plan and timings can change. Keep the bundled `results/` directory untouched for comparison. The benchmark fails immediately on any mismatch with greedy. It also records independent task correctness, since an incorrect model can agree with itself.

| File | Contents |
| --- | --- |
| [plan.json](results/plan.json) | Checkpoint digest, seed, setup time, measured block costs, draft, DP values, chosen widths and fixed-width sweep |
| [traces.jsonl](results/traces.jsonl) | 128 calibration continuations and 256 held-out greedy continuations |
| [timings.csv](results/timings.csv) | 6,400 timed requests with repeat, policy, microseconds, calls, waste and equality flags |
| [summary.json](results/summary.json) | Aggregate latencies, exact-match counts and paired intervals |

## How it works

1. **Target.** [model.py](spanplan/model.py) implements a two-layer pre-norm causal Transformer with two heads, width 48, a 96-unit ReLU MLP and learned absolute positions. The 51,024 parameters include separate input and output weights. The character vocabulary reserves 96 IDs. The target uses float32, greedy argmax, batch size one and an explicit key/value cache.
2. **Draft.** Generate greedy continuations on calibration prompts. For each column take its most common token, breaking ties by first appearance. Count each trace's run of consecutive matches from every column with a backwards scan. No second model or field-boundary labels are required.
3. **Profile.** Measure a warm target call for each k from 0 to 24 at different prefix lengths. Shuffle the order each round, discard three warmups and take the median of 101 samples. The fixed baseline minimises replayed cost on the same calibration traces. The agreement rule stops just before the first column with less than 80% agreement.
4. **Plan.** Let R(s,i) be the matching run on calibration trace s from position i. A block of k guesses costs C[k] and advances by one plus the number of accepted guesses. The planner stores the minimising k, using the smaller k on a tie.

```text
V[T] = 0
V[i] = min over 0 <= k <= min(K, T-i-1) of
       C[k] + mean over s of V[i + 1 + min(k, R(s,i))]
```

For each i, a histogram tracks traces that have already encountered a mismatch. The others all reach i+k+1. Updating those two totals takes constant time per candidate after the histogram is built. The DP sweep costs O(T(S+K)) time and O(ST+T+K) storage including the run table. S is the calibration count, T the output length and K the draft cap. The separate fixed-policy sweep takes O(STK) time in the worst case. Inference selects a width in O(1) time.

5. **Verify.** [decoding.py](spanplan/decoding.py) feeds the last committed token and k guesses through a single causal forward pass. With j matches, commit those j tokens and prediction j. That prediction corrects a mismatch or gives one bonus token. The next call overwrites rejected cache entries. The attention slice never reads past the new end. By induction, every committed token is the greedy choice under the same prefix, assuming stable argmax decisions. Near ties can be sensitive to floating-point kernels.

The DP is exact for its position-only cost model. Reaching a position can change the conditional distribution of future matches, especially inside a correlated field. Position-only calibration ignores that selection effect. The method assumes fixed-width outputs, aligned tokenisation and no early EOS. It gives no sampling, GPU or general LLM speed guarantee.

### Replay traces from another model

```bash
python -m spanplan.replay results/traces.jsonl results/plan.json
```

Provide a JSONL file with one `{"group":"calibration","tokens":[1,2,3]}` per calibration example and separate evaluation groups, for example `{"group":"heldout","tokens":[1,8,3]}`. All continuations must have the same token count. Token IDs can come from any vocabulary. Supply a second JSON file with a measured `cost_us` array where index k is the time for k+1 rows. Replay estimates mean decode cost and omits prefill. The oracle solves a separate DP knowing each future test sequence and serves only as a lower bound under that cost model.

### Retrain from scratch

```bash
python -m spanplan.train --seed 17 --steps 1100 --batch 16 --output runs/quotes.npz
python -m spanplan.bench --weights runs/quotes.npz --out runs/retrained
python -m spanplan.audit runs/retrained --weights runs/quotes.npz
```

[train.py](spanplan/train.py) implements backpropagation and Adam in NumPy. The training generator produces 17,600 draws from seed 17. The loss covers answer characters only. The [training log](weights/training.log) uses 48 teacher-forced validation prompts from seed 71. Full autoregressive test accuracy is evaluated separately. Small differences in numerical libraries can change learned weights.

## References and dependencies

- Leviathan, Kalman and Matias, [Fast Inference from Transformers via Speculative Decoding](https://proceedings.mlr.press/v202/leviathan23a.html), ICML 2023. This project uses the deterministic greedy case.
- [SpecDec++](https://arxiv.org/abs/2405.19715) and [Dynamic Speculation Lookahead](https://arxiv.org/abs/2405.04304) study adaptive draft lengths. The experiment here isolates an offline table for aligned records.
- [NumPy](https://numpy.org/) ([BSD licence](https://numpy.org/doc/stable/license.html)) is the only third-party Python runtime dependency. The bundled checkpoint was trained from scratch on the [synthetic generator](spanplan/records.py).

## Apple Silicon Reproduction

The benchmark was independently reproduced on a MacBook Air
with an Apple M2 processor, Python 3.12 and NumPy 2.5.5.

| Workload | Greedy p50 | SpanPlan p50 | Reported speedup |
|----------|------------|--------------|------------------|
| Shift    | 9.76 ms    | 2.57 ms      | 3.81x            |
| Uniform  | 9.74 ms    | 2.86 ms      | 3.43x            |

Both workloads used 32 evaluation prompts and 5 repetitions.
All evaluated decoding strategies matched the greedy outputs.
All 17 unit tests passed locally.

Raw benchmark data and environment information are available
in the results/macbook-m2 directory.

Reproduce the experiment using:

    export OPENBLAS_NUM_THREADS=1
    export OMP_NUM_THREADS=1
    export VECLIB_MAXIMUM_THREADS=1
    python -m spanplan.bench --n 32 --repeat 5

These measurements describe a small CPU-based Transformer
on a synthetic structured-generation workload. They should
not be interpreted as production-scale LLM speedups.
