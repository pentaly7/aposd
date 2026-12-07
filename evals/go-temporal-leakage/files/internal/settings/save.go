package settings

import (
	"fmt"
	"os"
	"sort"
	"strings"
)

// Format turns the map back into lines in the settings file format.
func Format(m map[string]string) []string {
	keys := make([]string, 0, len(m))
	for k := range m {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	lines := []string{"# generated settings"}
	for _, k := range keys {
		lines = append(lines, fmt.Sprintf("%s = %s", strings.ToLower(k), m[k]))
	}
	return lines
}

// WriteLines writes lines to path.
func WriteLines(path string, lines []string) error {
	return os.WriteFile(path, []byte(strings.Join(lines, "\n")+"\n"), 0o644)
}
