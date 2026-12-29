# 九大分類定義 v3

詞彙值不變。每則案件給一個主分類，可另給一個次分類。次分類不得與主分類相同。

## 判斷順序（先符合者為主分類）

依序檢查，第一個成立的類別為主分類。後面仍成立的類別，最多再取一個作為次分類。

1. **IMPERSONATION**：詐騙者自稱公務機關、警察、檢察、法院、銀行、電商或物流客服、平台驗證人員、公司主管、親友本人，或盜用親友或熟人帳號，並以此身分要求配合。假檢警即使要求交出提款卡、SIM 卡或接受監管，主分類仍是 IMPERSONATION；若同時交出帳戶工具，次分類為 MONEY_MULES；若以刑案恐嚇，次分類可為 THREAT_AND_EXTORTION。假客服、假平台驗證、解除分期、消費異常，只要摘要寫出客服、認證或驗證人員，主分類用 IMPERSONATION。只自稱「貸款專員」「補助專員」「某機構專員」或公司人員，沒有自稱銀行、政府、客服或平台驗證的，不算本條。
2. **MONEY_MULES**：在沒有第 1 條的冒充之下，詐騙者要求被害人提供、出售或出借帳戶、金融卡、存摺、網銀帳密、SIM 卡或門號，供他人使用；或要求被害人代收款項再轉出、提領、購買虛擬貨幣後交付。求職、貸款、補助若最後落到交卡、交帳密或代收轉帳，主分類是 MONEY_MULES。只提供一次驗證碼、但沒有交出帳戶工具或代轉款項的，不因驗證碼單獨成立本條。
3. **THREAT_AND_EXTORTION**：付款或交付的直接理由是威脅將發生的傷害、揭露私密影像、綁架、傷害親友、毀損財物，且沒有第 1 條的冒充。只有借款、沒有威脅的，不歸此類。
4. **INVESTMENT**：被害人被引導把錢投入自稱可獲利的標的、平台、彩券明牌、付費內線、博弈、打榜回利、儲值賺佣金或互助會，並以出金、獲利或中獎後領回為由繼續付款。以交友、應召或慈善開場、最後要求投資或加入獲利方案的，主分類是 INVESTMENT。
5. **ROMANCE**：以交友、婚姻、約會、色情應召或見面為名，要求付款、購買點數或交付財物，且沒有投資或回利標的。
6. **JOBS_AND_EMPLOYMENT**：以求職、兼職、家庭代工或任務佣金為名接觸，且沒有第 2 條的交帳戶或代收轉帳。
7. **CHARITY**：以捐款、急難救助或公益勸募為名收取金錢，且被害人不是在購買商品，也沒有被要求交出帳戶工具。
8. **UNEXPECTED_MONEY**：以中獎、發票兌獎、退稅、補助、遺產、意外退款、免費點數或誤匯需退回為名，要求先付款、提供帳戶資料或驗證碼。若同時有第 1 條的冒充客服或機關，主分類用 IMPERSONATION，次分類用 UNEXPECTED_MONEY。單純中獎通知後進入假網站填卡號，主分類用 UNEXPECTED_MONEY。
9. **PRODUCT_AND_SERVICE**：以買賣商品、預付型消費、遊戲點數、貸款代辦、算命改運、匯兌或其他有償服務為名，收取金錢或誘導不利操作，且沒有第 1 條的冒充。到店試戴後掉包商品，也歸此類。
10. **OTHER**：以上皆不成立。包含：摘要只寫帳戶遭盜刷或帳號被盜、沒有可歸類的接觸劇本；資料不足；熟人本人借款後不還、且沒有冒充或威脅。

補充規則：

- 只看詐騙者做了什麼、用什麼理由取得財物或帳號控制權。摘要與 165 類型衝突時以摘要為準。
- 165 類型「假慈善機關」若摘要寫的是補助、交卡或投資，依摘要分類，不因類型名稱歸 CHARITY。
- 同一案件不要因為出現兩個主題就給兩個主分類。

## CHARITY 慈善捐款

- 一句話：詐騙者以捐款、急難救助或公益勸募為名，向被害人收取金錢。
- English: The fraudster solicits money in the name of donations, emergency relief, or charitable fundraising.
- 納入：假慈善機構、急難救助、公益名義的募款，且被害人不是在購買商品，也沒有交出帳戶工具。
- 排除：宗教改運或算命服務歸 PRODUCT_AND_SERVICE。補助後要求交卡歸 MONEY_MULES。假冒政府發放補助且尚未交卡，歸 UNEXPECTED_MONEY。
- 典型例子：自稱慈善機構，邀請加入群組後要求大額捐款。

## INVESTMENT 金融投資

- 一句話：詐騙者以可獲利的投資、交易、明牌或抽成方案為名，誘導被害人投入資金。
- English: The fraudster induces the victim to put in money under the pretext of a profitable investment, trading scheme, lottery tip, or commission plan.
- 納入：假投資平台、假交友後引導投資、應召後要求儲值賺佣金、六合彩或今彩明牌、假投資購物、互助會吸金。
- 排除：只有中獎通知、沒有要被害人持續投入或購買明牌，歸 UNEXPECTED_MONEY。求職後被要求提供帳戶，歸 MONEY_MULES。
- 典型例子：網友介紹投資網站，先顯示獲利，出金時再要求繳稅或保證金。

## JOBS_AND_EMPLOYMENT 工作求職

- 一句話：詐騙者以工作、兼職或任務報酬為名接觸被害人。
- English: The fraudster approaches the victim with an offer of work, a side job, or paid tasks.
- 納入：假求職、家庭代工、刷單賺錢，且尚未轉成提供帳戶或代收轉帳。
- 排除：已要求提供帳戶、金融卡、門號或代收轉帳，歸 MONEY_MULES。
- 典型例子：社團刊登家庭代工，要求先繳保證金或購買材料。

## MONEY_MULES 錢騾車手

- 一句話：詐騙者要求被害人提供帳戶、卡片、門號，或代為收款後轉交。
- English: The fraudster asks the victim to provide an account, card, or phone number, or to receive and pass on funds.
- 納入：收購帳戶或門號、寄出金融卡、交出網銀帳密、代收款後轉出或購買虛擬貨幣、求職或貸款或補助後要求交卡。
- 排除：假檢警以調查為由要求交卡，主分類為 IMPERSONATION。被害人只是被騙走自己帳戶裡的錢，且沒有被要求把帳戶交給他人使用。
- 典型例子：對方以家庭代工為名，要求寄出提款卡以便匯入薪資。

## PRODUCT_AND_SERVICE 產品服務

- 一句話：詐騙者以商品、點數、貸款、算命或其他有償服務為名，收取金錢或誘導不利操作。
- English: The fraudster takes money or induces a harmful operation under the pretext of goods, points, loans, fortune-telling, or another paid service.
- 納入：網路購物、假網拍、遊戲點數、預付型消費、假貸款、假算命、匯兌，且摘要沒有假客服或假驗證人員。
- 排除：假客服解除分期或要求驗證轉帳，主分類依第 1 條。假投資平台歸 INVESTMENT。貸款後要求交卡歸 MONEY_MULES。
- 典型例子：社群看到低價商品，匯款後沒有出貨。到店試戴金飾後被掉包，也歸此類。

## ROMANCE 愛情交友

- 一句話：詐騙者以交友、婚姻、約會或色情應召為名，誘導被害人付款或交付財物。
- English: The fraudster uses dating, marriage, a meeting, or sexual services as the pretext to obtain payment or property.
- 納入：假交友徵婚、色情應召後要求購買點數或繳保證金、婚姻仲介收費，且沒有後續投資或回利方案。
- 排除：交友或應召後引導投資、儲值賺佣金或打榜回利，主分類為 INVESTMENT。
- 典型例子：交友軟體認識對象，對方以見面為由要求先購買點數。

## UNEXPECTED_MONEY 意外之財

- 一句話：詐騙者以中獎、退稅、補助、退款、免費點數或意外獲利為名，要求被害人先付款或提供帳戶資料。
- English: The fraudster uses a prize, tax refund, subsidy, refund, free points, or other unexpected gain as the pretext to demand advance payment or account details.
- 納入：中獎通知、發票兌獎、假退稅、假補助、免費遊戲點數、誤稱匯款後要求退回。
- 排除：假冒國稅局、健保署或客服且冒充本身是主要手段時，主分類依第 1 條為 IMPERSONATION。補助後要求交卡歸 MONEY_MULES。付費購買明牌歸 INVESTMENT。
- 典型例子：收到中獎通知，對方要求先繳稅金才能領獎。

## IMPERSONATION 身分冒充

- 一句話：詐騙者冒充機關、機構、客服、平台驗證人員、主管或親友，並以該身分要求被害人配合。
- English: The fraudster impersonates an agency, institution, customer-service or verification agent, supervisor, or acquaintance, and uses that identity to demand compliance.
- 納入：假檢警、假冒公務員、猜猜我是誰、盜用親友或熟人帳號、假客服解除分期、假冒銀行、購物後被導向假客服驗證。只自稱貸款專員或補助專員，不因「專員」二字歸此類。
- 排除：沒有冒充特定身分、只以威脅索款，歸 THREAT_AND_EXTORTION。
- 典型例子：來電自稱警察，要求把存款轉到監管帳戶。

## THREAT_AND_EXTORTION 威脅勒索

- 一句話：詐騙者以傷害、揭露私密內容或其他威脅，迫使被害人付款。
- English: The fraudster compels payment by threatening harm, exposure of private content, or another injury.
- 納入：假綁架、擄鴿勒贖、私密影像勒索、不以公務身分出現的恐嚇索款。
- 排除：假檢警以刑案恐嚇，主分類為 IMPERSONATION。只有親友出事要借錢、沒有威脅，不歸此類。
- 典型例子：視訊後以散布私密影像為由要求購買點數。

## OTHER 其他

- 一句話：案件無法依判斷順序歸入前九類。
- English: The case cannot be placed in the previous nine categories by the decision order.
- 納入：只描述盜刷或帳號被盜、標題為其他或未分類、摘要不足以判斷、熟人本人借款不還且沒有冒充或威脅。
- 排除：只要判斷順序中有一條成立，就不用 OTHER。盜用親友或熟人帳號後要求匯款或驗證碼，歸 IMPERSONATION。
- 典型例子：被害人發現信用卡遭盜刷，摘要沒有描述接觸過程。
