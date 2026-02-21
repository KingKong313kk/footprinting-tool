import requests
from bs4 import BeautifulSoup
import socket
import dns.resolver
import whois
from colorama import Fore, Style, init
from urllib.parse import urljoin
import sys

init(autoreset=True)

visited_urls = set()

def get_ip(domain):
    try:
        ip = socket.gethostbyname(domain)
        print(Fore.CYAN + f"[+] IP Address: {ip}")
    except:
        print(Fore.RED + "[-] Could not resolve IP")

def get_dns_records(domain):
    print(Fore.YELLOW + "\n[+] DNS Records:")
    try:
        for rdata in dns.resolver.resolve(domain, 'A'):
            print("A Record:", rdata.to_text())
        for rdata in dns.resolver.resolve(domain, 'MX'):
            print("MX Record:", rdata.exchange)
    except:
        print("No DNS records found")

def get_whois(domain):
    print(Fore.MAGENTA + "\n[+] WHOIS Information:")
    try:
        w = whois.whois(domain)
        print("Registrar:", w.registrar)
        print("Creation Date:", w.creation_date)
        print("Expiration Date:", w.expiration_date)
    except:
        print("WHOIS lookup failed")

def crawl(url, domain):
    try:
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')

        for link in soup.find_all("a"):
            href = link.get("href")
            if href:
                full_url = urljoin(url, href)
                if domain in full_url and full_url not in visited_urls:
                    visited_urls.add(full_url)
    except:
        pass

def main():
    if len(sys.argv) != 2:
        print("Usage: python footprint.py <domain>")
        return

    domain = sys.argv[1]
    if not domain.startswith("http"):
        url = "http://" + domain
    else:
        url = domain
        domain = domain.replace("http://", "").replace("https://", "")

    print(Fore.GREEN + f"\n[+] Starting Advanced Footprinting on {domain}\n")

    get_ip(domain)
    get_dns_records(domain)
    get_whois(domain)

    crawl(url, domain)

    print(Fore.BLUE + "\n[+] Discovered URLs:")
    for u in visited_urls:
        print(u)

    with open("output_urls.txt", "w") as f:
        for u in visited_urls:
            f.write(u + "\n")

    print(Fore.GREEN + "\n[+] All URLs saved in output_urls.txt")

if __name__ == "__main__":
    main()
