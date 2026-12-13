#!/usr/bin/env ruby
# frozen_string_literal: true
#
# export-redacted-vault.rb - Export a genealogy vault directory with living-person
# PII redaction (unless consent_recorded: true), contributor restriction checks,
# and AI-draft disclosure banners.
#
# Usage:
#   ruby scripts/export-redacted-vault.rb --source /path/to/vault --out /path/to/export

require "date"
require "fileutils"
require "optparse"
require "yaml"

options = {}
OptionParser.new do |opts|
  opts.banner = "Usage: export-redacted-vault.rb --source VAULT_DIR --out EXPORT_DIR"
  opts.on("--source DIR", "Source vault directory") { |v| options[:source] = v }
  opts.on("--out DIR", "Destination export directory (must be empty or new)") { |v| options[:out] = v }
end.parse!

abort "Both --source and --out are required" unless options[:source] && options[:out]

src = File.expand_path(options[:source])
dst = File.expand_path(options[:out])
abort "Source directory not found: #{src}" unless Dir.exist?(src)

FileUtils.mkdir_p(dst)

def parse_note(path)
  text = File.read(path, encoding: "utf-8")
  return [{}, text] unless text.start_with?("---\n")

  parts = text.split(/^---\s*$/, 3)
  return [{}, text] unless parts.length == 3

  fm = YAML.safe_load(parts[1], permitted_classes: [Date]) || {}
  [fm, parts[2]]
rescue Psych::SyntaxError, Psych::DisallowedClass
  [{}, text]
end

exported = 0
redacted_living = 0
withheld_restricted = 0
ai_disclosed = 0

Dir[File.join(src, "**/*.md")].sort.each do |path|
  rel = path.delete_prefix("#{src}/")
  next if rel.start_with?(".git/", ".private/", "_Toolkit/")

  fm, body = parse_note(path)
  target = File.join(dst, rel)
  FileUtils.mkdir_p(File.dirname(target))

  if fm["restricted"] == true && fm["consent_recorded"] != true
    withheld_restricted += 1
    out = +"---\n"
    out << YAML.dump({ "type" => fm["type"] || "note", "redacted" => true, "reason" => "Contributor restriction active" }).sub(/\A---\s*\n/, "")
    out << "---\n\n# Withheld\n\nThis note is restricted by contributor or privacy settings and omitted from export.\n"
    File.write(target, out)
    next
  end

  is_living = fm["type"] == "person" && (fm["life_status"] != "deceased" || fm["is_living"] == true)
  if is_living && fm["consent_recorded"] != true
    redacted_living += 1
    safe_fm = {
      "type" => "person",
      "name" => "Living",
      "life_status" => fm["life_status"] || "living",
      "is_living" => true,
      "consent_recorded" => false,
      "redacted" => true
    }
    safe_fm["ahnentafel"] = fm["ahnentafel"] if fm["ahnentafel"]
    out = +"---\n"
    out << YAML.dump(safe_fm).sub(/\A---\s*\n/, "")
    out << "---\n\n# Living Person\n\nIdentifying details, exact dates, locations, and notes are redacted because explicit sharing consent is not recorded.\n"
    File.write(target, out)
    next
  end

  content = File.read(path, encoding: "utf-8")
  if fm["is_ai_draft"] == true
    ai_disclosed += 1
    banner = if fm["human_verified"] == true
               "\n> AI disclosure: This material was AI assisted and verified against the source by a human.\n"
             else
               "\n> [UNVERIFIED AI DRAFT] AI-assisted output not yet verified by a human against original records.\n"
             end
    content = if content.start_with?("---\n")
                parts = content.split(/^---\s*$/, 3)
                "---\n#{parts[1].strip}\n---\n#{banner}#{parts[2]}"
              else
                "#{banner}#{content}"
              end
  end

  File.write(target, content)
  exported += 1
end

puts "export-redacted-vault: exported=#{exported} redacted_living=#{redacted_living} withheld_restricted=#{withheld_restricted} ai_disclosed=#{ai_disclosed}"
