// Small dependency-free JSON Schema subset for the three role contracts.
export function validate(schema, value) {
  const errors = [];
  const equal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  function check(s, v, path, out) {
    if (s.type) {
      const actual = v === null ? "null" : Array.isArray(v) ? "array" :
        Number.isInteger(v) ? "integer" : typeof v;
      const allowed = Array.isArray(s.type) ? s.type : [s.type];
      const valid = allowed.some(type => type === "number" ? (typeof v === "number") :
        type === "integer" ? Number.isInteger(v) : actual === type);
      if (!valid) { out.push(path + ": expected " + allowed.join("|")); return; }
    }
    if (Object.hasOwn(s, "const") && !equal(v, s.const)) out.push(path + ": invalid constant");
    if (s.enum && !s.enum.some(item => equal(item, v))) out.push(path + ": invalid enum");
    if (typeof v === "string") {
      if (s.minLength !== undefined && v.length < s.minLength) out.push(path + ": too short");
      if (s.pattern && !new RegExp(s.pattern).test(v)) out.push(path + ": pattern mismatch");
    }
    if (typeof v === "number" && s.minimum !== undefined && v < s.minimum) out.push(path + ": below minimum");
    if (Array.isArray(v)) {
      if (s.minItems !== undefined && v.length < s.minItems) out.push(path + ": too few items");
      if (s.maxItems !== undefined && v.length > s.maxItems) out.push(path + ": too many items");
      if (s.uniqueItems && new Set(v.map(item => JSON.stringify(item))).size !== v.length)
        out.push(path + ": duplicate items");
      if (s.items) v.forEach((item, i) => check(s.items, item, path + "[" + i + "]", out));
    }
    if (v !== null && typeof v === "object" && !Array.isArray(v)) {
      for (const key of s.required || []) {
        if (!Object.hasOwn(v, key)) out.push(path + ": missing " + key);
      }
      for (const [key, item] of Object.entries(v)) {
        if (Object.hasOwn(s.properties || {}, key)) check(s.properties[key], item, path + "." + key, out);
        else if (s.additionalProperties === false) out.push(path + ": unknown " + key);
      }
    }
    for (const subschema of s.allOf || []) check(subschema, v, path, out);
    if (s.if) {
      const conditional = [];
      check(s.if, v, path, conditional);
      const branch = conditional.length === 0 ? s.then : s.else;
      if (branch) check(branch, v, path, out);
    }
  }
  check(schema, value, "$", errors);
  return errors;
}
