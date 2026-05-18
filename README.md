# alpha-ctf-writeup

Personal CTF challenge writeup database. Each event has its own folder organized by category.

## Events

### TJCTF 2026 (May 15-17, 2026)
21 challenges solved across 6 categories.

| Category   | Solved | Challenges |
|------------|:------:|------------|
| web        | 3      | paper-trail, chained, free-cloud-storage |
| rev        | 3      | remoose, polaroid, maze-escape |
| crypto     | 4      | bit-leak, minervas-stopwatch, wavy, multiplication-as-a-service |
| forensics  | 5      | skeleton, voice-in-the-packet, check-the-fine-print, nesting, obscure-crusher-1 |
| misc       | 4      | delta-doodle, mind-blowers, erm-what-the-tj, leaky-gradient |
| pwn        | 2      | greetings, 0x78 |

See [tjctf2026/](./tjctf2026/) for full writeups.

## Structure

```
{event}/
  {category}/
    {challenge_name}/
      WRITEUP.md       — analysis, exploitation steps, flag
      solve.py         — solver script (if applicable)
      flag.*           — extracted flag artifact
      ...              — challenge files + intermediate artifacts
```

## Notes

- Only **solved** challenges (flag confirmed) are included.
- Large original challenge files (>5MB) are referenced in writeups but not committed; see `CHALLENGE_FILE_OMITTED.txt` placeholders where applicable.
- Unsolved attempts are kept in local working tree, not pushed.
