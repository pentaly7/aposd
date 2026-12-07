package main

import (
	"log"
	"os"
	"strings"

	"example.com/app/internal/settings"
)

func main() {
	path, key, value := os.Args[1], os.Args[2], os.Args[3]
	lines, err := settings.ReadLines(path)
	if err != nil {
		log.Fatal(err)
	}
	m := settings.Parse(lines)
	m[strings.ToLower(key)] = value
	if err := settings.WriteLines(path, settings.Format(m)); err != nil {
		log.Fatal(err)
	}
}
