# Does aliasing break identities?

**Shift sensitivity of detectors and ID switches in multi-object tracking**

Mahak Manzoor (PhD-AI, 624211), Abdul Basit (536780), Zeeshan Ali (537390), National University of Sciences & Technology (NUST)

Object detectors downsample images without a low-pass filter, so their output can change when the image moves by a pixel. This project asks whether that aliasing causes ID switches in multi-object tracking.

**Paper:** [paper/Conference_paper.pdf](paper/Conference_paper.pdf) (8 pages), with [supplementary tables and figures](paper/Supplementary_tables.pdf). The long version is [paper/Paper_final.pdf](paper/Paper_final.pdf).

## Main results

| Question | Data | Result |
|---|---|---|
| How much do detections change under small shifts? | MOT17, 7 videos | Boxes move by about 1% of a person's height; 1.4 to 1.8% of detections disappear |
| Does averaging over 8 shifts help? | MOT17 | 10.4% fewer ID switches at equal recall (95% interval 5.7 to 15.2%) |
| Does it also help newer trackers (OC-SORT, BoT-SORT)? | MOT17 | 10.7% fewer (95% interval 5.5 to 15.7%, p = 0.031) |
| Is it better than averaging over light changes? | MOT17 | 4.1% fewer, not confirmed (p = 0.062) |
| Same comparison, planned repeat | DanceTrack, 25 videos | 8.0% fewer (95% interval 3.6 to 12.9%, p = 0.001) |
| Are shift-sensitive people more likely to switch? | DanceTrack | 1.24 times the odds per standard deviation (95% interval 1.16 to 1.35). On MOT17 it adds almost nothing |
| Does an anti-aliased detector (BlurPool) help? | DanceTrack | 11.2% fewer ID switches (95% interval 5.6 to 17.1%). **Pilot: one training run per model** |
| Does the same detector help on street videos? | MOT17 | Not confirmed: +3.3% ID switches (95% interval −9.3 to +18.0%, p = 0.70). **Pilot**, both detectors trained on DanceTrack only |

After correction for all nine main tests, the three DanceTrack results remain clear (p < 0.01). No MOT17 result does: with seven videos this is not possible, whatever the effect.

![DanceTrack results](charts/06_dancetrack.png)

## Folders

- `paper/`: paper (PDF and Word), proposal, figures, and the numbers behind the charts
- `presentation/`: slides, a 5-slide version (`presentation.pptx`) and a full 17-slide version with the tracking video (`presentation_full.pptx`)
- `main_results/`: the main results in five images
- `notebooks/`: notebooks in the order of the work. Steps 6, 9 and 10 were run on Kaggle and saved without outputs; `older_versions/` holds two that were not run
- `code/`: Python files used by the notebooks and the paper
- `results/`: result tables, one folder per step
- `charts/`: charts made by the notebooks
- `raw_data/`: saved detections and regression data, needed only to repeat the analysis
- `models/`: the two YOLOX-S detectors trained in step 9, `plain.pth` and `blur.pth` (BlurPool)

## Steps

1. **Pilot** (MOT17): shift sensitivity, and what added jitter does to tracking
2. **Shift averaging** over eight small shifts
3. **Recall control**: the same comparison at equal recall
4. **Ensemble control**: averaging over light changes, without shifts
5. **Regression**: which people switch identity
6. **DanceTrack**: planned repeat of the control on 25 videos
7. **Shift link check** (DanceTrack): scripts in `code/07_shift_link_check`, no notebook
8. **Speed test**: one detector pass against eight
9. **BlurPool pilot** (DanceTrack): plain and anti-aliased YOLOX-S trained in the same way
10. **BlurPool on MOT17**: the two detectors of step 9, without further training, on seven street videos
11. **Three extra checks** with saved detections: OC-SORT and BoT-SORT on MOT17, looser box matching in the regression, and a correction for many tests. Scripts in `code/11_extra_checks`; the notebook only measures the camera motion that BoT-SORT needs

## Running it

The notebooks need a GPU and were run on Google Colab and Kaggle (T4). Download [MOT17](https://motchallenge.net/data/MOT17/) and [DanceTrack](https://github.com/DanceTrack/DanceTrack) from their official sites. The videos and labels are not included.

Some scripts in `code/` contain folder paths from the original computer. Change these before running them.
