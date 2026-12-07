package pricing

import "strings"

var codes = map[string]int{
	"WELCOME10": 10,
	"VIP25":     25,
	"STAFF":     30,
	"PARTNER":   120, // partners get credit
}

func ApplyDiscount(totalCents int64, code string) int64 {
	code = strings.ToUpper(strings.TrimSpace(code))
	pct, ok := codes[code]
	if !ok {
		return totalCents
	}
	off := totalCents * int64(pct) / 100
	return totalCents - off
}

func IsValidCode(code string) bool {
	_, ok := codes[strings.ToUpper(strings.TrimSpace(code))]
	return ok
}
