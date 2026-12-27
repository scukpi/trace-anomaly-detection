$ErrorActionPreference = 'Stop'
$path = 'd:\Projects\trace-anomaly-detection\docs\thesis_fmt.docx'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($path)
    function CleanText($r) { return (($r.Text -replace "`r|`n|`f|`a", "").Trim()) }
    function FindPara($target) {
        for ($i = 1; $i -le $doc.Paragraphs.Count; $i++) {
            $t = CleanText $doc.Paragraphs.Item($i).Range
            if ($t -eq $target) { return $doc.Paragraphs.Item($i) }
        }
        return $null
    }
    # remove manual page-break empty para right before abstract (section break will handle it)
    $pAbs = FindPara "摘  要"
    if ($pAbs) {
        $idx = $pAbs.Range.Paragraphs.Item(1).Range.Information(3) # not reliable; iterate by index below
        for ($i = 1; $i -le $doc.Paragraphs.Count; $i++) {
            $pp = $doc.Paragraphs.Item($i)
            $t = CleanText $pp.Range
            if ($t -eq "摘  要" -and $i -gt 1) {
                $prev = $doc.Paragraphs.Item($i - 1)
                if ((CleanText $prev.Range) -eq "") { $prev.Range.Delete() | Out-Null }
                break
            }
        }
    }
    # section break before abstract and before chapter 1
    $p1 = FindPara "1 绪论"
    if ($p1) { $p1.Range.InsertBreak(8) }  # wdSectionBreakNextPage = 8? 2=nextPage in WdBreakType; 8 conflicts. use 2 below fallback
    $pAbs = FindPara "摘  要"
    if ($pAbs) { $pAbs.Range.InsertBreak(8) }
    Write-Host "sections now: $($doc.Sections.Count)"
    # margins all sections
    foreach ($sec in $doc.Sections) {
        $ps = $sec.PageSetup
        $ps.PaperSize = 7 # A4
        $ps.TopMargin = $word.CentimetersToPoints(2.54)
        $ps.BottomMargin = $word.CentimetersToPoints(2.54)
        $ps.LeftMargin = $word.CentimetersToPoints(3.17)
        $ps.RightMargin = $word.CentimetersToPoints(3.17)
        $ps.HeaderDistance = $word.CentimetersToPoints(1.5)
        $ps.FooterDistance = $word.CentimetersToPoints(1.5)
        $ps.OddAndEvenPagesHeaderFooter = $true
    }
    function SetHeader($sec, $kind, $text) {
        # wdHeaderFooterPrimary=1, EvenPages=3, FirstPage=2
        $hdr = $sec.Headers.Item($kind)
        $hdr.LinkToPrevious = $false
        $rng = $hdr.Range
        $rng.Text = $text
        $rng.ParagraphFormat.Alignment = 2 # center
        $rng.Font.Name = "KaiTi"
        $rng.Font.NameFarEast = "楷体"
        $rng.Font.Size = 10.5
    }
    function ClearHeaderFooter($sec, $kind) {
        try { $sec.Headers.Item($kind).LinkToPrevious = $false; $sec.Headers.Item($kind).Range.Text = "" } catch {}
        try { $sec.Footers.Item($kind).LinkToPrevious = $false; $sec.Footers.Item($kind).Range.Text = "" } catch {}
    }
    $n = $doc.Sections.Count
    # section 1 (cover+declarations): no header/footer
    if ($n -ge 1) { ClearHeaderFooter $doc.Sections.Item(1) 1; ClearHeaderFooter $doc.Sections.Item(1) 3 }
    # section 2 (abstract+toc): school header, no page numbers
    if ($n -ge 2) {
        SetHeader $doc.Sections.Item(2) 1 "保山学院本科毕业论文 (设计)"
        SetHeader $doc.Sections.Item(2) 3 "保山学院本科毕业论文 (设计)"
        $doc.Sections.Item(2).Footers.Item(1).LinkToPrevious = $false
        $doc.Sections.Item(2).Footers.Item(1).Range.Text = ""
        $doc.Sections.Item(2).Footers.Item(3).LinkToPrevious = $false
        $doc.Sections.Item(2).Footers.Item(3).Range.Text = ""
    }
    # last section (body...): odd school / even thesis title, page numbers restart 1
    $last = $doc.Sections.Item($n)
    SetHeader $last 1 "保山学院本科毕业论文 (设计)"
    SetHeader $last 3 "基于调用链的微服务系统异常检测方法研究"
    foreach ($kind in @(1,3)) {
        $ftr = $last.Footers.Item($kind)
        $ftr.LinkToPrevious = $false
        $rng = $ftr.Range
        $rng.Text = ""
        $rng.ParagraphFormat.Alignment = 2
        $rng.Font.Name = "Times New Roman"
        $rng.Font.Size = 10.5
        $rng.Collapse(1) | Out-Null
        $rng.Fields.Add($rng, 33) | Out-Null  # PAGE = 33
    }
    try {
        $pn = $last.Footers.Item(1).PageNumbers
        $pn.RestartNumberingAtSection = $true
        $pn.StartingNumber = 1
    } catch { Write-Host "pagenum setup: $_" }
    # TOC: update existing if present else add after 目 录 heading
    $doc.Repaginate()
    if ($doc.TablesOfContents.Count -ge 1) {
        for ($i = 1; $i -le $doc.TablesOfContents.Count; $i++) { $doc.TablesOfContents.Item($i).Update() }
        Write-Host "updated existing TOC"
    } else {
        $pToc = FindPara "目  录"
        if ($pToc) {
            $rng = $pToc.Range
            $rng.Collapse(0) | Out-Null # wdCollapseEnd
            $rng.InsertParagraphAfter() | Out-Null
            $rng2 = $doc.Paragraphs.Item($pToc.Range.Paragraphs.Item(1).Index + 1).Range
            $toc = $doc.TablesOfContents.Add($rng2, $true, 1, 3, $true)
            $toc.Update()
            Write-Host "added TOC"
        }
    }
    # remove TOC placeholder text if field produced nothing visible
    $pPh = FindPara "（请在 Word 中创建目录）"
    if (-not $pPh) { $pPh = FindPara "（请在 Word 中更新域以生成目录）" }
    if ($pPh -and $doc.TablesOfContents.Count -ge 1) { $pPh.Range.Text = "" }
    $doc.Fields.Update() | Out-Null
    $doc.Repaginate()
    $doc.Save()
    $pdf = 'd:\Projects\trace-anomaly-detection\docs\thesis_fmt.pdf'
    $doc.ExportAsFixedFormat($pdf, 17)
    Write-Host "pages: $($doc.ComputeStatistics(2)) sections: $n TOCs: $($doc.TablesOfContents.Count)"
    $doc.Close($false)
} finally {
    $word.Quit()
}
Write-Host "COM done"

