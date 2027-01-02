use strict;
use warnings;

$pdf_mode = 4;
$lualatex = 'lualatex -interaction=nonstopmode -synctex=1 %O %S';

$clean_ext = 'aux log out fls fdb_latexmk synctex.gz run.xml';