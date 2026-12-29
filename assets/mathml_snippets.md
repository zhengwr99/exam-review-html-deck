# MathML 常用 snippets（原生、离线、无外链）

全局必加：`math{math-style:normal}`（否则行内 mfrac 子节点缩 0.7，破 38px 下限）。
减号统一 U+2212（−），不用 ASCII `-`；等号/加号不用全角。

## 分式（独立行优先）
```html
<math><mfrac><mrow><mi>k</mi></mrow><mrow><mi>x</mi></mrow></mfrac></math>
<math><mfrac><mrow><mo>−</mo><mi>b</mi><mo>±</mo><msqrt><mrow><msup><mi>b</mi><mn>2</mn></msup><mo>−</mo><mn>4</mn><mi>a</mi><mi>c</mi></mrow></msqrt></mrow><mrow><mn>2</mn><mi>a</mi></mrow></mfrac></math>
```

## 根号 / 上标 / 下标
```html
<math><msqrt><mn>13</mn></msqrt></math>
<math><msqrt><mrow><msup><mi>PP′</mi><mn>2</mn></msup><mo>+</mo><msup><mi>P′B</mi><mn>2</mn></msup></mrow></msqrt></math>
<math><msup><mi>x</mi><mn>2</mn></msup></math>
<math><msub><mi>x</mi><mn>1</mn></msub></math>
<math><msubsup><mi>x</mi><mn>1</mn><mn>2</mn></msubsup></math>
```

## 弧 / 角 / 三角形 / 圆
```html
<!-- 弧 BDC：mover + mo stretchy -->
<math><mover><mrow><mi>B</mi><mi>D</mi><mi>C</mi></mrow><mo>⌒</mo></mover></math>
<!-- 角/三角形/圆 用 Unicode 文本即可（∠ △ ⊙），不进 SVG text -->
∠APC=150°　△ABC　⊙O　Rt△ABC
```

## 方程组 / 分段（mtable）
```html
<math><mrow><mo>{</mo><mtable columnalign="left"><mtr><mtd><mi>y</mi><mo>=</mo><mo>−</mo><mi>x</mi><mo>+</mo><mn>180</mn></mtd></mtr><mtr><mtd><mi>y</mi><mo>=</mo><mn>600</mn><mo>/</mo><mi>x</mi></mtd></mtr></mtable></mrow></math>
```
（上例 `/` 仅示意 mtable 结构；实际交付一律改 mfrac，禁裸 `/`。）

## 图内标注
- 用 HTML 叠加层 `.ovl`（绝对定位百分比），内嵌 MathML；**MathML 不进 SVG `<text>`**。
- 字母 50–54px 粗；红/蓝语义见 02 色板。

## 伪公式黑名单（机检扫可见文本）
`/`、裸 `√`、`^`、`*`、`¼½`、全角 `＝＋`、ASCII 减号当减号。
丝带内纯文本结论；含分式的结论另起公式行（防丝带裁切）。