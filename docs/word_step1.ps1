$ErrorActionPreference = 'Stop'
$path = 'd:\Projects\trace-anomaly-detection\docs\thesis_fmt.docx'
Write-Host "step1 open"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($path, $false, $false)
    function CleanText($r) { return (($r.Text -replace "`r|`n|`f|`a", "").Trim()) }
    function FindIndex($target) {
        for ($i = 1; $i -le $doc.Paragraphs.Count; $i++) {
            if ((CleanText $doc.Paragraphs.Item($i).Range) -eq $target) { return $i }
        }
        return 0
    }
    # delete empty para immediately before abstract if it is a manual page break
    $ia = FindIndex "摘  要"
    Write-Host "abstract idx $ia total $($doc.Paragraphs.Count)"
    if ($ia -gt 1) {
        $prev = $doc.Paragraphs.Item($ia - 1)
        if ((CleanText $prev.Range) -eq "") { $prev.Range.Delete() | Out-Null; Write-Host "deleted empty before abstract" }
    }
    $ia = FindIndex "摘  要"
    $i1 = FindIndex "1 绪论"
    Write-Host "abstract $ia ch1 $i1"
    # Insert section breaks (wdSectionBreakNextPage = 8) at start of those paras, from last to first
    if ($i1 -gt 0) { ($doc.Paragraphs.Item($i1).Range).InsertBreak(8); Write-Host "break before ch1" }
    $ia = FindIndex "摘  要"
    if ($ia -gt 0) { ($doc.Paragraphs.Item($ia).Range).InsertBreak(8); Write-Host "break before abstract" }
    Write-Host "sections $($doc.Sections.Count)"
    foreach ($sec in $doc.Sections) {
        $ps = $sec.PageSetup
        $ps.PaperSize = 7
        $ps.TopMargin = $word.CentimetersToPoints(2.54)
        $ps.BottomMargin = $word.CentimetersToPoints(2.54)
        $ps.LeftMargin = $word.CentimetersToPoints(3.17)
        $ps.RightMargin = $word.CentimetersToPoints(3.17)
        $ps.HeaderDistance = $word.CentimetersToPoints(1.5)
        $ps.FooterDistance = $word.CentimetersToPoints(1.5)
        $ps.OddAndEvenPagesHeaderFooter = $true
    }
    function SetHdr($sec, $kind, $text) {
        $h = $sec.Headers.Item($kind)
        $h.LinkToPrevious = $false
        $h.Range.Text = $text
        $h.Range.ParagraphFormat.Alignment = 2
        $h.Range.Font.Name = "KaiTi"
        $h.Range.Font.NameFarEast = "楷体"
        $h.Range.Font.Size = 10.5
    }
    function ClearHF($sec, $kind) {
        $sec.Headers.Item($kind).LinkToPrevious = $false
        $sec.Headers.Item($kind).Range.Text = ""
        $sec.Footers.Item($kind).LinkToPrevious = $false
        $sec.Footers.Item($kind).Range.Text = ""
    }
    $n = $doc.Sections.Count
    ClearHF $doc.Sections.Item(1) 1
    ClearHF $doc.Sections.Item(1) 3
    if ($n -ge 2) {
        SetHdr $doc.Sections.Item(2) 1 "保山学院本科毕业论文 (设计)"
        SetHdr $doc.Sections.Item(2) 3 "保山学院本科毕业论文 (设计)"
        $doc.Sections.Item(2).Footers.Item(1).LinkToPrevious = $false
        $doc.Sections.Item(2).Footers.Item(1).Range.Text = ""
        $doc.Sections.Item(2).Footers.Item(3).LinkToPrevious = $false
        $doc.Sections.Item(2).Footers.Item(3).Range.Text = ""
    }
    $last = $doc.Sections.Item($n)
    SetHdr $last 1 "保山学院本科毕业论文 (设计)"
    SetHdr $last 3 "基于调用链的微服务系统异常检测方法研究"
    foreach ($kind in @(1,3)) {
        $f = $last.Footers.Item($kind)
        $f.LinkToPrevious = $false
        $r = $f.Range
        $r.Text = ""
        $r.ParagraphFormat.Alignment = 2
        $r.Font.Name = "Times New Roman"
        $r.Font.Size = 10.5
        $r.Collapse(1) | Out-Null
        [void]$r.Fields.Add($r, 33)
    }
    $pn = $last.Footers.Item(1).PageNumbers
    $pn.RestartNumberingAtSection = $true
    $pn.StartingNumber = 1
    Write-Host "saving"
    $doc.Save()
    Write-Host "step1 done sections $n"
} finally { $word.Quit() }
