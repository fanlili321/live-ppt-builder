on run argv
 set docName to item 1 of argv
 tell application "Keynote"
  set d to first document whose name starts with docName
  set n to 0
  repeat with i from 1 to count slides of d
   if not (skipped of slide i of d) then
    set tt to object text of default title item of slide i of d
    if tt contains "26只" then set n to i
    if tt contains "15只" then set k to i
   end if
  end repeat
  if n is 0 then return "no target"
  set oldTitle to object text of default title item of slide n of d
  duplicate slide k of d to after slide n of d
  set s to slide (n + 1) of d
  set object text of default title item of s to oldTitle
  repeat with t in text items of s
   if (object text of t) starts with "数据来源" then
    set object text of t to "数据来源：沪深交易所官网、Wind，截至2026年12月24日"
    set position of t to {480, 954}
   end if
  end repeat
  set tb to table 1 of s
  tell tb
   repeat with c from 1 to 5
    repeat with r from 2 to 16
     try
      unmerge cell c of row r
     end try
    end repeat
   end repeat
   delete column 5
   set row count to 17
   set vals to {¬
    {"宽基", "9只", "恒生指数", "HSI.HI"}, {"宽基", "9只", "恒生中国企业指数", "HSCEI.HI"}, {"宽基", "9只", "恒指ESG增强指数", "HSIESGS.HI"}, {"宽基", "9只", "中证香港100指数", "H11100.CSI"}, {"宽基", "9只", "MSCI香港中国互联互通精选指数", "756451N.MI"}, {"宽基", "9只", "富时强积金香港指数", "FTGPMPF028.FI"}, ¬
    {"红利", "7只", "恒生港股通红利低波动指数", "HSHYLV.HI"}, {"红利", "7只", "恒生高股息率指数", "HSHDYI.HI"}, {"红利", "7只", "恒生高息股30指数", "HSHD30.HI"}, {"红利", "7只", "恒生沪深港（特选企业）高股息率指数", "HSSSCHD.HI"}, {"红利", "7只", "中证香港红利指数", "H11140.CSI"}, {"红利", "7只", "中证国新港股通央企红利指数", "931722.CSI"}, ¬
    {"科技", "5只", "恒生科技指数", "HSTECH.HI"}, {"医药", "2只", "恒生生物科技指数", "HSBIO.HI"}, ¬
    {"中国股票", "3只", "MSCI中国指数（含部分A股和海外上市中概股）", "302400.MI"}, {"中国股票", "3只", "标普新中国行业指数（含部分A股和海外上市中概股）", "SPNCSUP.SPI"}}
   set hd to {"类别", "数量", "跟踪的指数", "指数代码"}
   repeat with c from 1 to 4
    set value of cell c of row 1 to item c of hd
   end repeat
   repeat with r from 1 to 16
    repeat with c from 1 to 4
     if c < 3 and r is in {2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 16} then
      set value of cell c of row (r + 1) to ""
     else
      set value of cell c of row (r + 1) to item c of (item r of vals)
     end if
    end repeat
   end repeat
   repeat with r from 2 to 17
    repeat with c from 1 to 4
     tell cell c of row r
      set font size to 26
      set alignment to center
      set vertical alignment to center
      set text color to {0, 0, 0}
      if c is 1 then
       set font name to "SourceHanSansCN-Bold"
       set background color to {64221, 59333, 41744}
      else
       set font name to "SourceHanSansCN-Normal"
       if (r mod 2) is 0 then
        set background color to {64757, 63324, 60784}
       else
        set background color to {65535, 65535, 65535}
       end if
      end if
     end tell
    end repeat
   end repeat
   repeat with a in {"A2:A7", "A8:A13", "A16:A17", "B2:B7", "B8:B13", "B16:B17"}
    merge range a
   end repeat
   set ws to {230, 180, 860, 330}
   repeat with c from 1 to 4
    set width of column c to item c of ws
   end repeat
   repeat with r from 1 to 17
    set height of row r to 41
   end repeat
  end tell
  set position of tb to {(1920 - (width of tb)) / 2, 247}
  set o to "new " & (n + 1) & " size " & (width of tb) & "x" & (height of tb) & " src "
  repeat with t in text items of s
   if (object text of t) starts with "数据来源" then set o to o & (item 1 of (position of t as list)) & "," & (item 2 of (position of t as list)) & "," & (width of t)
  end repeat
  repeat with r from 1 to 17
   set o to o & linefeed & (value of cell 1 of row r of tb) & "|" & (value of cell 2 of row r of tb) & "|" & (value of cell 3 of row r of tb) & "|" & (value of cell 4 of row r of tb)
  end repeat
  return o
 end tell
end run
