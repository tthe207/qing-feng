# 清俸折算簿

把今天的月薪按上海黄金交易所白银价格折成清代俸银，抽一张清代官员卡：看能当几品官，再和同品级清代官员比年龄。

- 网站：https://tthe207.github.io/qing-feng/
- `public/index.html`：整个页面，月薪和年龄只在浏览器里计算。
- `scripts/fetch-silver.mjs`：抓取上金所 Ag(T+D) 延时价，失败时退回近期收盘价或上一次的值。
- `.github/workflows/pages.yml`：每 30 分钟抓一次银价并重新发布到 GitHub Pages。
- `scripts/age-data/`：年龄样本的生成脚本。《缙绅录》量化数据库公开版（CGED-Q，CC0，https://doi.org/10.14711/dataset/E9GKRS）提供任职与品级，CBDB（https://cbdb.hsites.harvard.edu/ ，CC BY-NC-SA 4.0）提供生年，按姓名和籍贯配对。结果在 `rank_age_hist.json`，已内嵌进页面。

仅供娱乐，非商业用途。
