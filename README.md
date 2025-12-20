# Appliance Manuals Dataset
A comprehensive multi-task dataset for appliance manual understanding, featuring 100 appliances across 13 appliance categories with multiple tasks

## 🔗 Links

[<img src="https://img.shields.io/badge/arXiv-2512.00287-red.svg" alt="arXiv"/>](https://arxiv.org/abs/2512.00287)
[<img src="https://img.shields.io/badge/Project%20Page-View%20Details-blue.svg" alt="Project Page"/>](https://realappliance.github.io/)

## 📊 Dataset Overview

This dataset contains appliance manuals in multiple languages (Chinese, English, French, Spanish, German, etc.) covering various home appliances including:

- **Air Fryers**
- **Blenders** 
- **Coffee Machines**
- **Microwaves**
- **Ovens**
- **Rice Cookers**
- **Toasters**
- **Washing Machines**
- **Mixers**
- **Kettles**
- **Bread Makers**
- **Deep Fryers**
- **Slow Cookers**

### Dataset Statistics
- **Total Manuals**: 100 real appliance manuals
- **Task 1**: key page identification tasks
- **Task 2**: open planning tasks
- **Task 3**: part alignment tasks
- **Languages**: Chinese (CH), English (EN), French (FR), Spanish (SP), German (DE), etc.

## 🎯 Tasks

### Task 1: Key Page Finding
**Objective**: Identify which pages in an appliance manual contain part introductions with component names, functions, and diagrams.

**Input**: Images from appliance manual pages
**Output**: Page indices that contain part introduction content
**Samples**: 100 annotated examples

### Task 2: Open Planning
**Objective**: Generate robotic manipulation sequences based on manual instructions using predefined atomic actions.

**Atomic Actions**:
- `pick(obj)`, `place(obj, pos)`, `move(obj, start_pos, end_pos)`
- `open(obj)`, `close(obj)`, `rotate(obj, target, rotation_degrees)`
- `press(obj, target, num_of_press_times)`, `wait(time)`
- `push(obj, num_of_push_times)`, `set(obj, mode)`
- `hold(obj, num_of_hold_times)`, `lift(obj)`, `pour(obj)`

**Input**: Manual images + task description
**Output**: Sequence of atomic actions
**Samples**: ~980 planning examples

### Task 3: Part Alignment
**Objective**: Locate appliance parts in images by providing bounding box coordinates.

**Input**: Camera images of appliances + reference manual
**Output**: `[x1,y1,x2,y2]` bounding box coordinates

## 📁 Data Structure

```
dataset/
├── manuals_pdfs/                    # PDF manuals organized by appliance
│   ├── 001_airfryer_ch/
│   │   ├── 001_CH.pdf              # manual pdf with index and language as title
│   │   └── __pycache__/            # Processing cache
│   ├── 002_breadmachine_ch/
│   │   └── 002_CH.pdf
│   └── ... (100 appliance folders)
├── task_1_keypage.json             # Key page finding task
├── task_2_open_planning.json       # Open planning task
└── task_3_part_alignment.json      # Part alignment task
```

## 🚀 Usage

### Installation

```bash
git clone https://github.com/gaoyz1235/RealAppliance.git
```


## 📄 Citation

If you use this dataset in your research, please cite:

```bibtex
@misc{gao2025realappliancelethighfidelityappliance,
      title={RealAppliance: Let High-fidelity Appliance Assets Controllable and Workable as Aligned Real Manuals}, 
      author={Yuzheng Gao and Yuxing Long and Lei Kang and Yuchong Guo and Ziyan Yu and Shangqing Mao and Jiyao Zhang and Ruihai Wu and Dongjiang Li and Hui Shen and Hao Dong},
      year={2025},
      eprint={2512.00287},
      archivePrefix={arXiv},
      primaryClass={cs.RO},
      url={https://arxiv.org/abs/2512.00287}, 
}
```
