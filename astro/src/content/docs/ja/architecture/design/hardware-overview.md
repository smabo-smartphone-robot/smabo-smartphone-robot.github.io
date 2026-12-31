---
title: "ハードウェアの概要"
description: "ハードウェアの章で扱うことと、ページの一覧です。"
---

<div class="points">

**要旨**

- smabo-hardwareの3Dモデル（STEP・STL）で作る、ロボットの体の設計。
- 設計ファイル、部品表、部品の形、寸法とはめあい、材料と印刷、確かめ方を書く。
- 書く項目は、オープンソースのハードウェアと機構設計の資料で求められる項目に合わせた。

</div>

## この章で扱うこと

smabo-hardware（3Dプリントで作る体）の設計を書きます。
マイコンの配線とピンの割り当ては、[マイコンのハードウェア](/ja/architecture/design/mcu-hardware/)にあります。

## 書く項目

@tbl-hw01に、この章で書く項目と、その項目を選んだ根拠をまとめます。

| 項目 | 書くページ | 根拠 |
|---|---|---|
| 編集できる設計ファイルと、その置き場所 | [設計ファイル](/ja/architecture/design/hardware-files/) | オープンソースのハードウェアでは、もとの設計ファイルを公開する（[OSHWA](https://oshwa.org/resources/sharing-best-practices/)） |
| ライセンスと版の管理 | [設計ファイル](/ja/architecture/design/hardware-files/) | 設計ファイルにライセンスを付け、すべてのファイルを版で管理する（[OSHWA](https://oshwa.org/resources/sharing-best-practices/)・[認証の項目](https://certification.oshwa.org/process/documentation.html)） |
| 部品表（作る部品と買う部品、数） | [部品表](/ja/architecture/design/hardware-bom/) | 部品表は必須の資料（[OSHWAの認証](https://certification.oshwa.org/process/documentation.html)）。機構の部品表には部品・材料・数を書く（[Seeed](https://wiki.seeedstudio.com/service_for_fusion_manufacturing_documents/)） |
| 部品の形と、そう決めた理由 | [3Dプリントの部品](/ja/architecture/design/parts/) | 設計の文書には、設計の理由と部品を選んだ理由を書く（[DRDOの雛形](https://drdo.gov.in/drdo/sites/default/files/inline-files/08HwDesignDocumenttemplate.pdf)） |
| 寸法・公差・はめあい | [寸法とはめあい](/ja/architecture/design/hardware-fit/) | 部品の設計要素は形状・寸法・材料で、図面には公差とはめあいを指示する（[MISUMI](https://jp.misumi-ec.com/tech-info/work-knowledge/detailed-design/mech-detailed-design)・[日本規格協会](https://webdesk.jsa.or.jp/pdf/jsa/pdf_jsa_218.pdf)） |
| 材料と作り方 | [材料と印刷](/ja/architecture/design/hardware-print/) | 図面には材料と注記を書き、製造の資料には材料と仕上げを書く（[Seeed](https://wiki.seeedstudio.com/service_for_fusion_manufacturing_documents/)） |
| 組み立てと確かめ方 | [組み立てと確かめ方](/ja/architecture/design/hardware-verify/) | 組み立ての手順と、検査の要求を資料に含める（[Seeed](https://wiki.seeedstudio.com/service_for_fusion_manufacturing_documents/)・[OSHWAの認証](https://certification.oshwa.org/process/documentation.html)） |

: この章で書く項目 {#tbl-hw01}

組み立ての手順そのものは、ガイドにあります。
この章は、手順の裏にある決まりと理由を書きます。

## ページの一覧

設計ファイルと部品表で全体をつかみ、部品の形、寸法、印刷、確かめ方の順に読みます。
