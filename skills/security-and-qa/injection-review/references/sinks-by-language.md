# Injection sinks and safe replacements, by language

Read the section for the language under review. Each row: the sink to grep for, why it's
dangerous, and the structural fix. "Safe" means input cannot change the structure of the query,
command, template, or path. It doesn't mean "filtered".

## Contents

- [Python](#python)
- [JavaScript / TypeScript (Node)](#javascript--typescript-node)
- [Java / Kotlin (JVM)](#java--kotlin-jvm)
- [Go](#go)
- [Ruby / Rails](#ruby--rails)
- [PHP](#php)
- [C# / .NET](#c--net)
- [Traps that cross languages](#traps-that-cross-languages)

## Python

| Class | Sink | Safe replacement |
|---|---|---|
| SQL | `cursor.execute(f"...{x}")`, `"..." % x`, `.format(x)` | `cursor.execute("... WHERE id = %s", (x,))` (placeholder style depends on driver: `%s`, `?`, `:name`) |
| SQL (Django) | `.raw(f"...")`, `.extra(where=[...])`, `RawSQL(f"...")`, `order_by(request.GET["sort"])` | ORM filters; `.raw("... %s", [x])`; allowlist dict for sort fields |
| SQL (SQLAlchemy) | `text(f"...")`, `session.execute(f"...")` | `text("... = :id").bindparams(id=x)`; Core/ORM expressions |
| Command | `os.system`, `os.popen`, `subprocess.*(..., shell=True)` | `subprocess.run(["tool", "--", x], check=True)` |
| Code | `eval`, `exec`, `compile` on input | `ast.literal_eval` for literals; a dispatch dict for "which function" |
| Deserialization | `pickle.loads`, `yaml.load(..., Loader=yaml.Loader)`, `shelve`, `jsonpickle` | `json.loads`; `yaml.safe_load` |
| Template | `jinja2.Template(user_text)`, `render_template_string(user_text)` | Fixed template files; pass input as variables only |
| XSS | `Markup(x)`, `\|safe`, `mark_safe(x)`, `format_html` with pre-joined strings | Autoescaping; `format_html("<b>{}</b>", x)`; `nh3.clean` for user HTML |
| Path | `open(base + name)`, `os.path.join(base, name)`, `send_file(name)` | `(base / name).resolve().is_relative_to(base.resolve())`; `send_from_directory` |
| Archive | `tarfile.extractall()`, `zipfile.extractall()` on untrusted archives | `tar.extractall(filter="data")` (3.12+, backported to 3.8.17+); validate each zip member path |
| XXE | `lxml.etree.parse` with defaults on untrusted XML, `xml.dom.minidom` | `defusedxml` |
| SSRF | `requests.get(url)`, `httpx`, `urllib.request.urlopen(url)` | Host allowlist; else resolve, reject private/link-local IPs, pin the IP, recheck redirects |

`os.path.join("/srv/files", "/etc/passwd")` returns `/etc/passwd`. An absolute second argument
throws the base away, so joining alone never contains a path.

## JavaScript / TypeScript (Node)

| Class | Sink | Safe replacement |
|---|---|---|
| SQL | `` db.query(`... ${x}`) ``, `knex.raw(str)`, `sequelize.query(str)`, `$queryRawUnsafe` | Placeholders (`?` / `$1`) with a values array; Prisma `` $queryRaw`... ${x}` `` (tagged template is parameterized) |
| NoSQL | `collection.find(req.body)`, `{ user: req.body.user }` where `user` can be `{"$ne": null}`; `$where` | Cast to the expected type (`String(x)`); reject objects; schema validation (zod, joi); `sanitizeFilter` in Mongoose |
| Command | `child_process.exec`, `execSync`, `spawn(..., { shell: true })` | `execFile` / `spawn("tool", ["--", x])` |
| Code | `eval`, `new Function(str)`, `setTimeout(str)`, `vm.runIn*Context` (not a security boundary) | Don't evaluate input; a dispatch map |
| Prototype pollution | Deep merge of user JSON (`_.merge`, `_.set`, hand-rolled merge), keys like `__proto__`, `constructor.prototype` | Reject those keys; `Object.create(null)` maps; `Map`; schema validation |
| XSS (DOM) | `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `href`/`src` from input (`javascript:`) | `textContent`; DOMPurify for user HTML; allow only `http:`/`https:` URLs |
| XSS (frameworks) | `dangerouslySetInnerHTML`, `v-html`, Angular `bypassSecurityTrust*`, `[innerHTML]` | Framework escaping; sanitize before any bypass |
| Path | `path.join(base, x)`, `fs.readFile(x)`, `res.sendFile(x)` | `path.resolve(base, x)` then check `startsWith(base + path.sep)`; `res.sendFile(name, { root })` |
| SSRF | `fetch(url)`, `axios(url)`, `got(url)` | Same rules as Python; check after DNS resolution and on every redirect |

## Java / Kotlin (JVM)

| Class | Sink | Safe replacement |
|---|---|---|
| SQL | `Statement.executeQuery("..." + x)`, `createNativeQuery("..." + x)` | `PreparedStatement` with `?`; `setParameter` |
| JPQL / HQL | `em.createQuery("... '" + x + "'")` | Named parameters (`:name`) and `setParameter`; Criteria API |
| Command | `Runtime.exec("sh -c " + x)`, `ProcessBuilder("sh", "-c", x)` | `new ProcessBuilder("tool", "--", x)` (no shell) |
| Deserialization | `ObjectInputStream.readObject`, `XMLDecoder`, Jackson default typing, XStream without allowlist | JSON to concrete types; `ObjectInputFilter` allowlist if Java serialization is unavoidable |
| Expression | SpEL `parseExpression(x)`, OGNL, MVEL, `ScriptEngine.eval` | Never evaluate input; `SimpleEvaluationContext` for SpEL if unavoidable |
| XXE | `DocumentBuilderFactory`, `SAXParserFactory`, `XMLInputFactory` with defaults | `setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)` |
| XSS | JSP `<%= x %>`, Thymeleaf `th:utext` | `<c:out>`; `th:text`; OWASP Java Encoder |
| Path | `new File(base, x)`, `Paths.get(base, x)` | `base.resolve(x).normalize()` then `startsWith(base)` |
| SSRF | `new URL(x).openConnection()`, `RestTemplate`, `WebClient`, `HttpClient` | Host allowlist; IP checks after resolution |

## Go

| Class | Sink | Safe replacement |
|---|---|---|
| SQL | `db.Query(fmt.Sprintf("... %s", x))` | `db.Query("... WHERE id = $1", x)` (`?` for MySQL) |
| Command | `exec.Command("sh", "-c", x)`; `exec.Command(x, ...)` with a user-chosen binary | `exec.Command("tool", "--", x)` with a fixed binary |
| Template | `text/template` rendering HTML; `template.HTML(x)`, `template.JS(x)` on input | `html/template` (context-aware escaping); never convert input to those types |
| Path | `filepath.Join(base, x)` (cleans `..` but can still leave `base`) | `filepath.IsLocal(x)` (Go 1.20+) before joining, or `os.OpenRoot(base)` (Go 1.24+) |
| SSRF | `http.Get(x)`, `http.Client` default dialer | Custom `net.Dialer` with a `Control` func that rejects private IPs at connect time |

## Ruby / Rails

| Class | Sink | Safe replacement |
|---|---|---|
| SQL | `where("name = '#{x}'")`, `find_by_sql("...#{x}")`, `order(params[:sort])`, `pluck(params[:col])`, `exists?(params[:id])` with a string | `where(name: x)`, `where("name = ?", x)`; allowlist sort columns |
| Command | `system("cmd #{x}")`, backticks, `%x{}`, `exec(str)`, `Open3.capture2(str)` | `system("cmd", x)`; `Open3.capture2("cmd", x)` (argument list, no shell) |
| `Kernel#open` | `open(params[:file])` | A leading `\|` runs a command. Use `File.open` |
| Code / dispatch | `eval`, `instance_eval`, `send(params[:method])`, `params[:type].constantize` | Allowlist hash of allowed methods or classes |
| Deserialization | `Marshal.load`, `YAML.unsafe_load` (and `YAML.load` before Psych 4) | `JSON.parse`; `YAML.safe_load` |
| XSS | `.html_safe`, `raw(x)`, `<%== x %>`, `link_to x, params[:url]` | ERB escaping; `sanitize(x)`; validate URL scheme |
| Path | `send_file(params[:path])`, `File.join(base, x)` | Look files up by ID; `File.expand_path` then prefix check |

## PHP

| Class | Sink | Safe replacement |
|---|---|---|
| SQL | `mysqli_query($db, "... $x")`, `$pdo->query("... $x")` | `$pdo->prepare("... = ?")->execute([$x])` |
| Command | `exec`, `system`, `shell_exec`, `passthru`, backticks, `popen`, `proc_open` with a string | `proc_open([...])` with an array (PHP 7.4+); `escapeshellarg` only as a last resort |
| Include | `include $_GET["page"]`, `require` with user path | Allowlist of page names mapped to files |
| Code | `eval`, `create_function`, `assert($string)` on old PHP | Don't evaluate input |
| Deserialization | `unserialize($input)` | `json_decode`; or `unserialize($x, ["allowed_classes" => false])` |
| XSS | `echo $x`, Blade `{!! $x !!}`, Twig `\|raw` | `htmlspecialchars($x, ENT_QUOTES, 'UTF-8')`; `{{ }}` autoescaping |
| Path | `file_get_contents($base . $x)`, `readfile` | `realpath` then prefix check against the real base |

## C# / .NET

| Class | Sink | Safe replacement |
|---|---|---|
| SQL | `new SqlCommand("..." + x)`, EF Core `FromSqlRaw($"...{x}")`, `ExecuteSqlRaw($"...")` | `SqlParameter`; `FromSql($"...{x}")` / `FromSqlInterpolated` (interpolation becomes parameters); LINQ |
| Command | `Process.Start("cmd.exe", "/c " + x)`, `ProcessStartInfo.Arguments = str` | `ProcessStartInfo.ArgumentList.Add(x)` with `UseShellExecute = false` |
| Deserialization | `BinaryFormatter`, `NetDataContractSerializer`, Json.NET `TypeNameHandling` other than `None` | `System.Text.Json` to concrete types |
| XSS | `@Html.Raw(x)`, `HtmlString(x)` | Razor encoding; `HtmlSanitizer` for user HTML |
| Path | `Path.Combine(base, x)` (an absolute `x` discards `base`) | `Path.GetFullPath(Path.Combine(base, x))` then `StartsWith(fullBase + Path.DirectorySeparatorChar)` |
| XXE | `XmlDocument` / `XmlTextReader` with an `XmlResolver` on .NET Framework | `XmlReaderSettings { DtdProcessing = DtdProcessing.Prohibit }` |

## Traps that cross languages

- **Identifiers can't be parameters.** Table, column, and sort direction need an allowlist map,
  in every driver.
- **`LIKE` patterns.** A parameterized `LIKE ?` is still open to `%` and `_` wildcard abuse
  (slow scans, unintended matches). Escape them when the input should match literally.
- **Second-order injection.** Data that was safely stored can be concatenated later by a report
  job, an admin screen, or a migration. Trace stored values to every place they're read.
- **Log injection.** Newlines in user input forge log lines. Use structured logging (JSON
  fields), not string concatenation.
- **Header injection.** CR/LF in a value placed in a response header or email header splits it.
  Reject `\r` and `\n`.
