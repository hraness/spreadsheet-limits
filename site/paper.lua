-- Use Pandoc's LaTeX writer for the manuscript text, including all link targets.
local function latex(blocks)
  return pandoc.write(pandoc.Pandoc(blocks), "latex"):gsub("%s+$", "")
end

local function raw(s)
  return pandoc.RawBlock("latex", s)
end

local function typeset_table(tbl, caption)
  -- Allocate space by content: the last column of the case table contains prose.
  local widths = { [2]={.75,.25}, [3]={.21,.30,.49},
                   [4]={.42,.14,.15,.29}, [6]={.25,.14,.12,.19,.12,.18} }
  local columns = {}
  local n = #tbl.colspecs
  for i, spec in ipairs(tbl.colspecs) do
    local align = spec[1] == "AlignRight" and "\\raggedleft" or "\\raggedright"
    columns[i] = string.format(">{%s\\arraybackslash}p{%.3f\\tablewidth}", align, widths[n][i])
  end
  local parts = {"\\begin{table}[!htbp]\\centering\\small"}
  if caption then table.insert(parts, "\\parbox{\\linewidth}{" .. latex({caption}) .. "}\\par\\smallskip") end
  table.insert(parts, string.format("\\setlength{\\tablewidth}{\\dimexpr\\linewidth-%d\\tabcolsep\\relax}", 2*(n-1)))
  table.insert(parts, "\\begin{tabular}{@{}" .. table.concat(columns) .. "@{}}\\toprule")
  local function row(r, head)
    local cells = {}
    for i, cell in ipairs(r.cells) do
      local s = latex(cell.contents)
      cells[i] = head and ("\\textbf{" .. s .. "}") or s
    end
    table.insert(parts, table.concat(cells, " & ") .. " \\\\")
  end
  for _,r in ipairs(tbl.head.rows) do row(r, true) end
  table.insert(parts, "\\midrule")
  for _,body in ipairs(tbl.bodies) do
    for _,r in ipairs(body.body) do row(r, false) end
  end
  table.insert(parts, "\\bottomrule\\end{tabular}\\end{table}")
  return raw(table.concat(parts, "\n"))
end

-- Preserve scientific notation when the text font lacks Unicode modifier glyphs.
function Str(word)
  if not word.text:match("⁻⁹") and not word.text:match("₂") then return end
  local text = word.text:gsub("⁻⁹", "<sup>−9</sup>"):gsub("₂", "<sub>2</sub>")
  return pandoc.read(text, "html").blocks[1].content
end

function Pandoc(doc)
  local blocks = doc.blocks
  local out = {}
  local function add(s) table.insert(out, s) end
  doc.meta.author = pandoc.MetaInlines(blocks[1].content)
  local i = 2
  while i <= #blocks do
    local b, following = blocks[i], blocks[i+1]
    local prefix = b.t == "Para" and pandoc.utils.stringify(b) or ""
    if b.t == "Header" and b.identifier == "references" then
      add(raw("\\FloatBarrier"))
      add(b)
      add(raw("\\small\\setlength{\\parindent}{-1em}\\setlength{\\leftskip}{1em}\\setlength{\\parskip}{3pt}"))
    elseif prefix:match("^Figure %d+%.") then
      local pic = following and following.content and following.content[1]
      assert(pic and pic.t == "Image", "Figure caption must precede its image")
      add(raw("\\begin{figure}[!htbp]\\centering\n\\includegraphics[width=\\linewidth]{" ..
        pic.src .. "}\\par\\smallskip\n\\parbox{\\linewidth}{\\small " .. latex({b}) .. "}\\end{figure}"))
      i = i + 1
      if blocks[i+1] and blocks[i+1].t == "Para" and not pandoc.utils.stringify(blocks[i+1]):match("^Table %d+%.") then
        add(raw("\\FloatBarrier"))
      end
    elseif prefix:match("^Table %d+%.") then
      assert(following and following.t == "Table", "Table caption must precede its table")
      add(typeset_table(following, b))
      i = i + 1
    elseif b.t == "Table" then
      add(typeset_table(b))
    else
      add(b)
    end
    i = i + 1
  end
  return pandoc.Pandoc(out, doc.meta)
end
