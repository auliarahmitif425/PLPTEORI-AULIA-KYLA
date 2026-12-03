# MANAGEMENT — Latihan Semantic Analysis (No.1, No.3, No.4)

Satu folder untuk semua jawaban. Jalankan semua perintah dari dalam folder ini.

| Jawaban | Perintah |
|---|---|
| No.1 Parse tree Tree-sitter | `python parse_tree.py` |
| No.3 Code analyzer | `python -m pyflakes simple_order_management.py` dan `python -m mypy simple_order_management.py --check-untyped-defs` |
| No.4 DSL EBNF + Lark | `python main.py` |

Instalasi: `pip install -r requirements.txt`. Untuk No.3 tambahkan `pip install -r requirements-dev.txt` (pyflakes dan mypy).
Keluaran semua perintah di bawah sudah disimpan di folder `hasil/` untuk lampiran laporan.

## No.4 — DSL pemeriksa tipe numerik (int / float)

Pipeline mengikuti PPT "Persiapan Pipeline Interpreter Lark":

```
Jalur A: simple_order_management.py → Tree-sitter (CST) → Extractor (program_info) ─┐
                                                                                     ├→ Evaluator → Report
Jalur B: rules/numeric.dsl → EBNF + Lark (parse tree) → Interpreter (rule objects) ─┘
```

```
MANAGEMENT/
├── main.py                       # integrasi pipeline
├── parse_tree.py                 # No.1
├── simple_order_management.py    # source yang dianalisis (Order System, berisi error)
├── requirements.txt
├── requirements-dev.txt          # pyflakes, mypy (No.3)
├── treesitter/  parser.py, extractor.py     # CST -> program_info
├── dsl/         grammar.lark, parser.py, interpreter.py   # grammar, parse, interpreter + evaluator
├── rules/       numeric.dsl                 # 35 aturan untuk Order System
├── reports/     result.py
├── samples/     simple_order_management_fixed.py   # versi perbaikan (Lampiran 9)
│                bad.dsl (syntax error DSL), error.dsl (fungsi tidak ada)
├── tests/       test_pipeline.py            # 27 test
│                test_rules_gabungan.py      # 5 test: numeric.dsl, versi perbaikan, bad.dsl, error.dsl
└── hasil/       keluaran perintah untuk lampiran laporan (lihat tabel di bawah)
```

Perintah:

```
python main.py                                  # source + rules bawaan
python main.py <file.py> <aturan.dsl>           # file lain
python main.py --tree                           # cetak juga parse tree DSL (tahap 3)
python main.py --only-problems                  # hanya FAIL dan ERROR
python main.py samples/simple_order_management_fixed.py     # versi perbaikan: 38/38 PASS
python -m unittest discover -s tests -v         # 32 test
```
Exit code: 0 semua PASS, 1 ada FAIL, 2 ada ERROR atau input tidak valid.

### Grammar EBNF

```ebnf
program          = check_statement , { check_statement } ;
check_statement  = function_check | call_check ;

function_check   = "CHECK" , "FUNCTION" , NAME , func_requirement , { func_requirement } , "END" ;
call_check       = "CHECK" , "CALL" , NAME , call_requirement , { call_requirement } , "END" ;

func_requirement = param_rule | variable_rule | return_rule | operator_rule ;
call_requirement = arg_rule ;

param_rule       = "PARAM" , NAME , "TYPE" , NUMTYPE ;
variable_rule    = "VARIABLE" , NAME , "TYPE" , NUMTYPE ;
return_rule      = "RETURN" , "TYPE" , NUMTYPE ;
operator_rule    = "REQUIRE" , "NUMERIC" , "OPERANDS" ;
arg_rule         = "ARG" , NUMBER , "TYPE" , NUMTYPE ;

NUMTYPE = "int" | "float" ;
NAME    = letter , { letter | digit | "_" } , [ "." , letter , { letter | digit | "_" } ] ;
NUMBER  = digit , { digit } ;
```

### Arti aturan dan keputusan kelompok

| Aturan | PASS bila |
|---|---|
| `CHECK FUNCTION f` | fungsi/metode `f` ada. Tidak ada atau ambigu → **ERROR** |
| `PARAM p TYPE t` | anotasi parameter `p` sama persis dengan `t` |
| `VARIABLE v TYPE t` | semua assignment ke `v` kompatibel dengan `t` |
| `RETURN TYPE t` | anotasi `->` (bila ada) sama dengan `t`, dan semua `return` kompatibel |
| `REQUIRE NUMERIC OPERANDS` | operand semua operator `+ - * / // % **` bertipe int/float |
| `CHECK CALL f` + `ARG n TYPE t` | argumen ke-n **di setiap pemanggilan** kompatibel. Satu baris hasil per pemanggilan |

- **int → float boleh** (widening), berlaku sama untuk variabel, argumen, dan return. float → int dan str ↔ numerik tidak.
- **`Kelas.metode` pada `CHECK CALL`** hanya mencocokkan pemanggilan yang penerimanya bertipe `Kelas` (`order.add_item(...)` → `Order.add_item`). Tanpa `Kelas.`, semua pemanggilan bernama itu dicek.
- Status **ERROR** berarti aturan tidak dapat dievaluasi (fungsi tidak ada, tipe tidak dapat disimpulkan statis, DSL tidak valid). Bukan PASS dan bukan FAIL.
- Nomor baris mengacu pada `simple_order_management.py`.

### Hasil

| Source | Hasil |
|---|---|
| `simple_order_management.py` | 34/38 PASS — 3 FAIL, 1 ERROR |
| `samples/simple_order_management_fixed.py` | 38/38 PASS |

Isi folder `hasil/` (semua dibuat dari kode dan source di folder ini):

| File | Perintah | Isi |
|---|---|---|
| `no1_parse_tree.txt` | `python parse_tree.py` | parse tree Tree-sitter |
| `no3_pyflakes_mypy.txt` | `python -m pyflakes ...` dan `python -m mypy ...` | keluaran code analyzer No.3 |
| `no4_numeric_source_asli.txt` | `python main.py` | 34/38 PASS (3 FAIL, 1 ERROR) |
| `no4_numeric_source_perbaikan.txt` | `python main.py samples/simple_order_management_fixed.py` | 38/38 PASS |
| `no4_parse_tree_dsl.txt` | `python main.py --tree` | parse tree DSL dari Lark, lalu laporan |
| `no4_bad_dsl.txt` | `python main.py simple_order_management.py samples/bad.dsl` | DSL tidak valid ditolak Lark (ERROR, baris 2 kolom 25) |
| `no4_error_dsl.txt` | `python main.py simple_order_management.py samples/error.dsl` | fungsi tidak ada (3 ERROR) |
| `tes_unit.txt` | `python -m unittest discover -s tests -v` | 32 test lulus |

#### Perbandingan dengan hasil No.3 (pyflakes dan mypy)

| Temuan pada `simple_order_management.py` | pyflakes | mypy | DSL (`numeric.dsl`) |
|---|---|---|---|
| `order_status` tidak terdefinisi (baris 65) | ya | ya | tidak (masalah scope, bukan tipe) |
| `calculate_tax("0.11")`, str untuk float (baris 48) | tidak | ya | **FAIL** `CALL Order.calculate_tax: ARG 1` |
| `"Total: " + total`, str + int (baris 76) | tidak | ya | **FAIL** `REQUIRE NUMERIC OPERANDS` dan **FAIL** `RETURN TYPE float` |
| float dimasukkan ke `total` yang disimpulkan int (baris 75) | tidak | ya | tidak FAIL: int diterima sebagai float. `VARIABLE total` **ERROR** karena `products: list` tanpa tipe elemen (baris 73 dan 75) |
| `items = []` butuh anotasi (baris 11) | tidak | ya | tidak (bukan aturan numerik) |
| `order.id` (baris 53) dan `product.quantity` (baris 73), atribut tidak ada | tidak | tidak | tidak (butuh attribute resolution) |

- No.3 luas tetapi tidak bisa dikonfigurasi. No.4 otomatis dan bisa dipakai ulang untuk source lain, tetapi hanya memeriksa apa yang ditulis di aturan DSL.
- Kesalahan tipe numerik (str untuk float, operand str) ketemu persis dengan nomor baris. Kesalahan atribut dan identifier butuh name resolution, bukan type checking numerik.
- Pada kasus `total`, mypy menyimpulkan `int` dari `total = 0`, lalu mengeluh saat diberi float. DSL memakai aturan widening int → float yang sama dengan `ARG` dan `RETURN`, sehingga tidak menandainya sebagai pelanggaran.
- Status ERROR sengaja dipisah dari FAIL: "tidak bisa dibuktikan" tidak dianggap benar maupun salah. Di `samples/simple_order_management_fixed.py`, parameter `products: list` diganti `items: list[tuple[Product, int]]` supaya tipe elemennya bisa disimpulkan, sehingga hasilnya 38/38 PASS.
