"""
Comprehensive global email provider database.
600+ domains with IMAP / POP3 server configurations.
Format parsed from: domain:imap_host:port
"""

from core.models import ServerConfig, Protocol


def _imap(host: str, port: int = 993, priority: int = 1) -> ServerConfig:
    """Shorthand: IMAP SSL entry."""
    proto = Protocol.IMAP_SSL if port == 993 else Protocol.IMAP
    return ServerConfig(host, port, proto, priority)


def _pop(host: str, port: int = 995, priority: int = 2) -> ServerConfig:
    """Shorthand: POP3 SSL or plain POP3 entry."""
    proto = Protocol.POP3_SSL if port == 995 else Protocol.POP3
    return ServerConfig(host, port, proto, priority)


# ─────────────────────────────────────────────────────────────────────────────
# MASTER PROVIDER DATABASE
# domain (str) → list[ServerConfig]  ordered by priority
# ─────────────────────────────────────────────────────────────────────────────
PROVIDER_DATABASE: dict[str, list[ServerConfig]] = {

    # ══════════════════════════════════════════════════════════════════════════
    # GOOGLE
    # ══════════════════════════════════════════════════════════════════════════
    "gmail.com": [
        _imap("imap.gmail.com",      993, 1),
        _imap("imap.googlemail.com", 993, 2),
        _pop ("pop.gmail.com",       995, 3),
    ],
    "googlemail.com": [
        _imap("imap.gmail.com",      993, 1),
        _imap("imap.googlemail.com", 993, 2),
    ],
    "google.com": [
        _imap("imap.gmail.com",      993, 1),
        _imap("imap.googlemail.com", 993, 2),
    ],
    "gmail.plala.or.jp": [
        _imap("gmail.mail.plala.or.jp", 993, 1),
    ],
    # Google-hosted aliases
    "mozilla.com":           [_imap("imap.googlemail.com", 993)],
    "mozillafoundation.org": [_imap("imap.googlemail.com", 993)],
    "jazztel.es": [
        _imap("imap.gmail.com",      993, 1),
        _imap("imap.googlemail.com", 993, 2),
    ],

    # ══════════════════════════════════════════════════════════════════════════
    # MICROSOFT — Outlook / Hotmail / Live / MSN
    # ══════════════════════════════════════════════════════════════════════════
    "outlook.com": [
        _imap("imap-mail.outlook.com",   993, 1),
        _imap("outlook.office365.com",   993, 2),
        _pop ("outlook.office365.com",   995, 3),
    ],
    "hotmail.com":    [_imap("imap-mail.outlook.com", 993, 1), _imap("outlook.office365.com", 993, 2)],
    "hotmail.co.uk":  [_imap("imap-mail.outlook.com", 993)],
    "hotmail.co.jp":  [_imap("imap-mail.outlook.com", 993)],
    "hotmail.com.br": [_imap("imap-mail.outlook.com", 993)],
    "hotmail.de":     [_imap("imap-mail.outlook.com", 993)],
    "hotmail.es":     [_imap("imap-mail.outlook.com", 993)],
    "hotmail.fr":     [_imap("imap-mail.outlook.com", 993)],
    "hotmail.it":     [_imap("imap-mail.outlook.com", 993)],
    "hotmail.ca":     [_imap("imap-mail.outlook.com", 993)],
    "live.com":   [_imap("imap-mail.outlook.com", 993, 1), _imap("outlook.office365.com", 993, 2)],
    "live.at":    [_imap("imap-mail.outlook.com", 993)],
    "live.ca":    [_imap("imap-mail.outlook.com", 993)],
    "live.co.jp": [_imap("imap-mail.outlook.com", 993)],
    "live.co.uk": [_imap("imap-mail.outlook.com", 993)],
    "live.de":    [_imap("imap-mail.outlook.com", 993)],
    "live.fr":    [_imap("imap-mail.outlook.com", 993)],
    "live.it":    [_imap("imap-mail.outlook.com", 993)],
    "live.jp":    [_imap("imap-mail.outlook.com", 993)],
    "live.nl":    [_imap("imap-mail.outlook.com", 993)],
    "msn.com":    [_imap("imap-mail.outlook.com", 993, 1), _imap("outlook.office365.com", 993, 2)],
    "passport.com":[_imap("outlook.office365.com", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # YAHOO — all regional variants
    # ══════════════════════════════════════════════════════════════════════════
    "yahoo.com":    [_imap("imap.mail.yahoo.com", 993, 1), _pop("pop.mail.yahoo.com", 995, 2)],
    "yahoo.ca":     [_imap("imap.mail.yahoo.com", 993, 1), _pop("pop.mail.yahoo.com", 995, 2)],
    "yahoo.co.jp":  [_pop("pop.mail.yahoo.co.jp",  995, 1)],
    "yahoo.co.nz":  [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.co.uk":  [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.com.ar": [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.com.au": [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.com.br": [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.com.mx": [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.de":     [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.es":     [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.fr":     [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.gr":     [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.it":     [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.no":     [_imap("imap.mail.yahoo.com",  993)],
    "yahoo.se":     [_imap("imap.mail.yahoo.com",  993)],
    "yahoodns.net": [_imap("imap.mail.yahoo.com",  993)],
    "ymail.com":    [_imap("imap.mail.yahoo.com",  993, 1), _pop("pop.mail.yahoo.com", 995, 2)],
    "rocketmail.com":[_imap("imap.mail.yahoo.com", 993, 1), _pop("pop.mail.yahoo.com", 995, 2)],
    "myyahoo.com":  [_imap("imap.mail.yahoo.com",  993)],
    "ybb.ne.jp":    [_pop("ybbpop.mail.yahoo.co.jp", 995)],

    # ══════════════════════════════════════════════════════════════════════════
    # AOL / VERIZON / AIM
    # ══════════════════════════════════════════════════════════════════════════
    "aol.com": [
        _imap("imap.aol.com",    993, 1),
        _imap("imap.de.aol.com", 993, 2),
        _pop ("pop.aol.com",     995, 3),
    ],
    "aol.de":       [_imap("imap.aim.com",  993)],
    "aim.com": [
        _imap("imap.aim.com",  993, 1),
        _imap("imap.aol.com",  993, 2),
    ],
    "netscape.net": [_imap("imap.aol.com",  993)],
    "verizon.net":  [_pop("pop.verizon.net", 995, 1)],

    # ══════════════════════════════════════════════════════════════════════════
    # APPLE / iCLOUD
    # ══════════════════════════════════════════════════════════════════════════
    "icloud.com": [_imap("imap.mail.me.com", 993)],
    "me.com":     [_imap("imap.mail.me.com", 993)],
    "mac.com":    [_imap("imap.mail.me.com", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # AT&T / SBC / BELLSOUTH family
    # ══════════════════════════════════════════════════════════════════════════
    "att.net":       [_pop("inbound.att.net",  995, 1)],
    "sbcglobal.net": [_pop("inbound.att.net",  995, 1)],
    "bellsouth.net": [_pop("inbound.att.net",  995, 1)],
    "pacbell.net":   [_pop("inbound.att.net",  995, 1)],
    "ameritech.net": [_pop("inbound.att.net",  995, 1)],
    "swbell.net":    [_pop("inbound.att.net",  995, 1)],
    "nvbell.net":    [_pop("inbound.att.net",  995, 1)],
    "flash.net":     [_pop("inbound.att.net",  995, 1)],
    "prodigy.net":   [_pop("inbound.att.net",  995, 1)],
    "snet.net":      [_pop("inbound.att.net",  995, 1)],
    "wans.net":      [_pop("inbound.att.net",  995, 1)],
    "currently.com": [_pop("inbound.att.net",  995, 1)],

    # ══════════════════════════════════════════════════════════════════════════
    # COMCAST / XFINITY
    # ══════════════════════════════════════════════════════════════════════════
    "comcast.net": [
        _imap("imap.comcast.net",  993, 1),
        _imap("mail.comcast.net",  993, 2),
        _pop ("pop3.comcast.net",  995, 3),
    ],
    "xfinity.com": [_imap("imap.comcast.net", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # COX
    # ══════════════════════════════════════════════════════════════════════════
    "cox.net": [_imap("imap.cox.net", 993, 1), _pop("pop.cox.net", 995, 2)],

    # ══════════════════════════════════════════════════════════════════════════
    # CHARTER / SPECTRUM / ROADRUNNER / TWC
    # ══════════════════════════════════════════════════════════════════════════
    "charter.com":    [_imap("mobile.charter.net", 993)],
    "charter.net":    [_imap("mobile.charter.net", 993, 1), _pop("pop.charter.net", 995, 2)],
    "spectrum.net":   [_imap("mobile.charter.net", 993)],
    "roadrunner.com": [_imap("mobile.charter.net", 993, 1), _pop("pop-server.roadrunner.com", 995, 2)],
    "rr.com": [
        _imap("mobile.charter.net", 993, 1),
        _imap("mail.twc.com",       993, 2),
    ],
    "twc.com": [_imap("mail.twc.com", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # CENTURYLINK / CENTURYTEL / EMBARQ / LUMEN
    # ══════════════════════════════════════════════════════════════════════════
    "centurylink.net": [_imap("imap.centurylink.net", 993, 1), _pop("pop.centurylink.net",  995, 2)],
    "centurytel.net":  [_pop("pop.centurytel.net",   995, 1)],
    "embarqmail.com":  [_pop("pop.centurylink.net",  995, 1)],
    "q.com":           [_imap("mail.q.com",           995, 1)],
    "clds.net":        [_pop("pop.centurytel.net",    995)],
    "coastalnow.net":  [_pop("pop.centurytel.net",    995)],
    "cochill.net":     [_pop("pop.centurytel.net",    995)],
    "cswnet.com":      [_pop("pop.centurytel.net",    995)],
    "emadisonriver.com":[_pop("pop.centurytel.net",   995)],
    "emadisonriver.net":[_pop("pop.centurytel.net",   995)],
    "gallatinriver.net":[_pop("pop.centurytel.net",   995)],
    "grics.net":       [_pop("pop.centurytel.net",    995)],
    "gulftel.com":     [_pop("pop.centurytel.net",    995)],
    "madisonriver.biz":[_pop("pop.centurytel.net",    995)],
    "mebtel.net":      [_pop("pop.centurytel.net",    995)],

    # ══════════════════════════════════════════════════════════════════════════
    # FRONTIER
    # ══════════════════════════════════════════════════════════════════════════
    "frontier.com":   [_imap("imap.frontier.com", 993, 1), _pop("pop.frontier.com",  995, 2)],
    "frontiernet.net":[_imap("imap.frontier.com", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # WINDSTREAM
    # ══════════════════════════════════════════════════════════════════════════
    "windstream.net": [_imap("imap.windstream.net", 993, 1), _pop("pop.windstream.net", 995, 2)],

    # ══════════════════════════════════════════════════════════════════════════
    # EARTHLINK / MINDSPRING / NETCOM
    # ══════════════════════════════════════════════════════════════════════════
    "earthlink.net":  [_imap("imap.earthlink.net", 143, 1), _pop("pop.earthlink.net",  995, 2)],
    "mindspring.com": [_imap("imap.earthlink.net", 143)],
    "ix.netcom.com":  [_imap("imap.earthlink.net", 143)],

    # ══════════════════════════════════════════════════════════════════════════
    # JUNO / NETZERO
    # ══════════════════════════════════════════════════════════════════════════
    "juno.com":    [_imap("imap.juno.com",    993, 1), _pop("pop.juno.com",    995, 2)],
    "netzero.net": [_imap("imap.netzero.net", 993, 1), _pop("pop.netzero.net", 995, 2)],

    # ══════════════════════════════════════════════════════════════════════════
    # OPTIMUM / RCN / SUDDENLINK / MEDIACOM / WOW
    # ══════════════════════════════════════════════════════════════════════════
    "optonline.net":  [_imap("mail.optonline.net", 993, 1), _pop("pop.optonline.net",  995, 2)],
    "rcn.com":        [_imap("imap.rcn.com",        993, 1), _pop("pop.rcn.com",        995, 2)],
    "suddenlink.net": [_imap("imap.suddenlink.net", 993, 1), _pop("pop.suddenlink.net", 995, 2)],
    "mediacombb.net": [_imap("imap.mediacombb.net", 993)],
    "wowway.com":     [_imap("imap.wowway.com",     993)],

    # ══════════════════════════════════════════════════════════════════════════
    # OTHER US PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "fuse.net":         [_imap("imap.fuse.net",          993)],
    "buckeye-express.com":[_imap("imap.buckeye-express.com", 993)],
    "buckeyeexpress.com":[_imap("imap.buckeyeexpress.com", 993)],
    "bex.net":          [_imap("imap.bex.net",           993)],
    "elpasotel.net":    [_pop("pop3.elpasotel.net",      995)],
    "peoplepc.com":     [_imap("imap.peoplepc.com",      143)],
    "ptd.net":          [_imap("promail.ptd.net",         993)],
    "secureserver.net": [_pop("pop.secureserver.net",    995)],
    "emailsrvr.com":    [_imap("secure.emailsrvr.com",   993)],
    "cs.com":           [_imap("imap.cs.com",            993)],

    # ══════════════════════════════════════════════════════════════════════════
    # CANADIAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "bell.net":       [_imap("imap.bell.net",  993, 1), _pop("pop.bell.net",  995, 2)],
    "bellnet.ca":     [_imap("imap.bell.net",  993, 1), _imap("imap.bellnet.ca", 993, 2)],
    "sympatico.ca":   [_imap("imap.bell.net",  993, 1), _pop("pop.bell.net",  995, 2)],
    "rogers.com":     [_imap("imap.rogers.com",993, 1), _pop("pop.rogers.com",995, 2)],
    "shaw.ca":        [_imap("imap.shaw.ca",   993, 1), _pop("pop.shaw.ca",   995, 2)],
    "telus.net":      [_imap("imap.telus.net", 993, 1), _pop("pop.telus.net", 995, 2)],
    "sasktel.net":    [_imap("imap.sasktel.net",993, 1), _pop("pop.sasktel.net",995, 2)],
    "mts.net":        [_imap("imap.mts.net",   993)],
    "mymts.net":      [_imap("imap.mymts.net", 993)],
    "cogeco.ca":      [_imap("imap.cogeco.ca", 993, 1), _pop("pop.cogeco.ca", 995, 2)],
    "videotron.ca":   [_imap("imap.videotron.ca",993, 1), _pop("pop.videotron.ca",995, 2)],
    "eastlink.ca":    [_imap("imap.eastlink.ca",993, 1), _pop("pop.eastlink.ca",995, 2)],
    "teksavvy.com":   [_imap("imap.teksavvy.com",993)],
    "cgocable.ca":    [_imap("imap.cgocable.ca", 993)],
    "lantic.net":     [_imap("imap.lantic.net",  993)],

    # ══════════════════════════════════════════════════════════════════════════
    # MAIL.COM / GMX family (United Internet)
    # ══════════════════════════════════════════════════════════════════════════
    "mail.com":        [_imap("imap.mail.com", 993, 1), _pop("pop.mail.com",  995, 2)],
    "email.com":       [_imap("imap.mail.com", 993)],
    "usa.com":         [_imap("imap.mail.com", 993)],
    "consultant.com":  [_imap("imap.mail.com", 993)],
    "post.com":        [_imap("imap.mail.com", 993)],
    "dr.com":          [_imap("imap.mail.com", 993)],
    "engineer.com":    [_imap("imap.mail.com", 993)],
    "techie.com":      [_imap("imap.mail.com", 993)],
    "2die4.com":       [_imap("imap.mail.com", 993)],
    "accountant.com":  [_imap("imap.mail.com", 993)],
    "activist.com":    [_imap("imap.mail.com", 993)],
    "adexec.com":      [_imap("imap.mail.com", 993)],
    "africamail.com":  [_imap("imap.mail.com", 993)],
    "aircraftmail.com":[_imap("imap.mail.com", 993)],
    "alabama.usa.com": [_imap("imap.mail.com", 993)],
    "alaska.usa.com":  [_imap("imap.mail.com", 993)],
    "allergist.com":   [_imap("imap.mail.com", 993)],
    "alumni.com":      [_imap("imap.mail.com", 993)],
    "alumnidirector.com":[_imap("imap.mail.com", 993)],
    "americamail.com": [_imap("imap.mail.com", 993)],
    "amorous.com":     [_imap("imap.mail.com", 993)],
    "angelic.com":     [_imap("imap.mail.com", 993)],
    "aqua.plala.or.jp":[_imap("aqua.mail.plala.or.jp", 110)],
    "archaeologist.com":[_imap("imap.mail.com", 993)],
    "arizona.usa.com": [_imap("imap.mail.com", 993)],
    "artlover.com":    [_imap("imap.mail.com", 993)],
    "asia-mail.com":   [_imap("imap.mail.com", 993)],
    "atheist.com":     [_imap("imap.mail.com", 993)],
    "australiamail.com":[_imap("imap.mail.com", 993)],
    "bartender.net":   [_imap("imap.mail.com", 993)],
    "berlin.com":      [_imap("imap.mail.com", 993)],
    "bigger.com":      [_imap("imap.mail.com", 993)],
    "bikerider.com":   [_imap("imap.mail.com", 993)],
    "birdlover.com":   [_imap("imap.mail.com", 993)],
    "blader.com":      [_imap("imap.mail.com", 993)],
    "boardermail.com": [_imap("imap.mail.com", 993)],
    "brazilmail.com":  [_imap("imap.mail.com", 993)],
    "brew-master.com": [_imap("imap.mail.com", 993)],
    "california.usa.com":[_imap("imap.mail.com", 993)],
    "californiamail.com":[_imap("imap.mail.com", 993)],
    "caress.com":      [_imap("imap.mail.com", 993)],
    "catlover.com":    [_imap("imap.mail.com", 993)],
    "cheerful.com":    [_imap("imap.mail.com", 993)],
    "chef.net":        [_imap("imap.mail.com", 993)],
    "chemist.com":     [_imap("imap.mail.com", 993)],
    "chinamail.com":   [_imap("imap.mail.com", 993)],
    "clerk.com":       [_imap("imap.mail.com", 993)],
    "cliffhanger.com": [_imap("imap.mail.com", 993)],
    "collector.org":   [_imap("imap.mail.com", 993)],
    "columnist.com":   [_imap("imap.mail.com", 993)],
    "comic.com":       [_imap("imap.mail.com", 993)],
    "computer4u.com":  [_imap("imap.mail.com", 993)],
    "contractor.net":  [_imap("imap.mail.com", 993)],
    "coolsite.net":    [_imap("imap.mail.com", 993)],
    "counsellor.com":  [_imap("imap.mail.com", 993)],
    "count.com":       [_imap("imap.mail.com", 993)],
    "couple.com":      [_imap("imap.mail.com", 993)],
    "cutey.com":       [_imap("imap.mail.com", 993)],
    "cyber-wizard.com":[_imap("imap.mail.com", 993)],
    "cyberdude.com":   [_imap("imap.mail.com", 993)],
    "cybergal.com":    [_imap("imap.mail.com", 993)],
    "dallasmail.com":  [_imap("imap.mail.com", 993)],
    "dbzmail.com":     [_imap("imap.mail.com", 993)],
    "deliveryman.com": [_imap("imap.mail.com", 993)],
    "diplomats.com":   [_imap("imap.mail.com", 993)],
    "disciples.com":   [_imap("imap.mail.com", 993)],
    "doctor.com":      [_imap("imap.mail.com", 993)],
    "doglover.com":    [_imap("imap.mail.com", 993)],
    "doramail.com":    [_imap("imap.mail.com", 993)],
    "dublin.com":      [_imap("imap.mail.com", 993)],
    "earthling.net":   [_imap("imap.mail.com", 993)],
    "elvisfan.com":    [_imap("imap.mail.com", 993)],
    "email.com":       [_imap("imap.mail.com", 993)],
    "europe.com":      [_imap("imap.mail.com", 993)],
    "europemail.com":  [_imap("imap.mail.com", 993)],
    "execs.com":       [_imap("imap.mail.com", 993)],
    "fan.com":         [_imap("imap.mail.com", 993)],
    "feelings.com":    [_imap("imap.mail.com", 993)],
    "financier.com":   [_imap("imap.mail.com", 993)],
    "fireman.net":     [_imap("imap.mail.com", 993)],
    "florida.usa.com": [_imap("imap.mail.com", 993)],
    "footballer.com":  [_imap("imap.mail.com", 993)],
    "gardener.com":    [_imap("imap.mail.com", 993)],
    "geologist.com":   [_imap("imap.mail.com", 993)],
    "germanymail.com": [_imap("imap.mail.com", 993)],
    "graduate.org":    [_imap("imap.mail.com", 993)],
    "graphic-designer.com":[_imap("imap.mail.com", 993)],
    "hackermail.com":  [_imap("imap.mail.com", 993)],
    "hairdresser.net": [_imap("imap.mail.com", 993)],
    "hilarious.com":   [_imap("imap.mail.com", 993)],
    "hockeymail.com":  [_imap("imap.mail.com", 993)],
    "homemail.com":    [_imap("imap.mail.com", 993)],
    "hot-shot.com":    [_imap("imap.mail.com", 993)],
    "hour.com":        [_imap("imap.mail.com", 993)],
    "humanoid.net":    [_imap("imap.mail.com", 993)],
    "illinois.usa.com":[_imap("imap.mail.com", 993)],
    "iname.com":       [_imap("imap.mail.com", 993)],
    "innocent.com":    [_imap("imap.mail.com", 993)],
    "inorbit.com":     [_imap("imap.mail.com", 993)],
    "instruction.com": [_imap("imap.mail.com", 993)],
    "instructor.net":  [_imap("imap.mail.com", 993)],
    "insurer.com":     [_imap("imap.mail.com", 993)],
    "irelandmail.com": [_imap("imap.mail.com", 993)],
    "italymail.com":   [_imap("imap.mail.com", 993)],
    "japan.com":       [_imap("imap.mail.com", 993)],
    "journalist.com":  [_imap("imap.mail.com", 993)],
    "keromail.com":    [_imap("imap.mail.com", 993)],
    "kittymail.com":   [_imap("imap.mail.com", 993)],
    "koreamail.com":   [_imap("imap.mail.com", 993)],
    "lawyer.com":      [_imap("imap.mail.com", 993)],
    "legislator.com":  [_imap("imap.mail.com", 993)],
    "linuxmail.org":   [_imap("imap.mail.com", 993)],
    "london.com":      [_imap("imap.mail.com", 993)],
    "loveable.com":    [_imap("imap.mail.com", 993)],
    "lovecat.com":     [_imap("imap.mail.com", 993)],
    "mad.scientist.com":[_imap("imap.mail.com", 993)],
    "madonnafan.com":  [_imap("imap.mail.com", 993)],
    "madrid.com":      [_imap("imap.mail.com", 993)],
    "mail.org":        [_imap("imap.mail.com", 993)],
    "marchmail.com":   [_imap("imap.mail.com", 993)],
    "mexicomail.com":  [_imap("imap.mail.com", 993)],
    "mindless.com":    [_imap("imap.mail.com", 993)],
    "minister.com":    [_imap("imap.mail.com", 993)],
    "mobsters.com":    [_imap("imap.mail.com", 993)],
    "monarchy.com":    [_imap("imap.mail.com", 993)],
    "moscowmail.com":  [_imap("imap.mail.com", 993)],
    "munich.com":      [_imap("imap.mail.com", 993)],
    "musician.org":    [_imap("imap.mail.com", 993)],
    "muslim.com":      [_imap("imap.mail.com", 993)],
    "myself.com":      [_imap("imap.mail.com", 993)],
    "newyork.usa.com": [_imap("imap.mail.com", 993)],
    "null.net":        [_imap("imap.mail.com", 993)],
    "nycmail.com":     [_imap("imap.mail.com", 993)],
    "oath.com":        [_imap("imap.mail.com", 993)],
    "optician.com":    [_imap("imap.mail.com", 993)],
    "pacificwest.com": [_imap("imap.mail.com", 993)],
    "petlover.com":    [_imap("imap.mail.com", 993)],
    "photographer.net":[_imap("imap.mail.com", 993)],
    "playful.com":     [_imap("imap.mail.com", 993)],
    "poetic.com":      [_imap("imap.mail.com", 993)],
    "politician.com":  [_imap("imap.mail.com", 993)],
    "popstar.com":     [_imap("imap.mail.com", 993)],
    "presidency.com":  [_imap("imap.mail.com", 993)],
    "priest.com":      [_imap("imap.mail.com", 993)],
    "programmer.net":  [_imap("imap.mail.com", 993)],
    "publicist.com":   [_imap("imap.mail.com", 993)],
    "realtyagent.com": [_imap("imap.mail.com", 993)],
    "reborn.com":      [_imap("imap.mail.com", 993)],
    "reggaefan.com":   [_imap("imap.mail.com", 993)],
    "religious.com":   [_imap("imap.mail.com", 993)],
    "repairman.com":   [_imap("imap.mail.com", 993)],
    "representative.com":[_imap("imap.mail.com", 993)],
    "rescueteam.com":  [_imap("imap.mail.com", 993)],
    "revenue.com":     [_imap("imap.mail.com", 993)],
    "rocketship.com":  [_imap("imap.mail.com", 993)],
    "rockfan.com":     [_imap("imap.mail.com", 993)],
    "rome.com":        [_imap("imap.mail.com", 993)],
    "royal.net":       [_imap("imap.mail.com", 993)],
    "saintly.com":     [_imap("imap.mail.com", 993)],
    "salesperson.net": [_imap("imap.mail.com", 993)],
    "sanfranmail.com": [_imap("imap.mail.com", 993)],
    "scientist.com":   [_imap("imap.mail.com", 993)],
    "scotlandmail.com":[_imap("imap.mail.com", 993)],
    "secretary.net":   [_imap("imap.mail.com", 993)],
    "seductive.com":   [_imap("imap.mail.com", 993)],
    "singapore.com":   [_imap("imap.mail.com", 993)],
    "snakebite.com":   [_imap("imap.mail.com", 993)],
    "songwriter.net":  [_imap("imap.mail.com", 993)],
    "soon.com":        [_imap("imap.mail.com", 993)],
    "spainmail.com":   [_imap("imap.mail.com", 993)],
    "teachers.org":    [_imap("imap.mail.com", 993)],
    "technologist.com":[_imap("imap.mail.com", 993)],
    "texas.usa.com":   [_imap("imap.mail.com", 993)],
    "thegame.com":     [_imap("imap.mail.com", 993)],
    "therapist.net":   [_imap("imap.mail.com", 993)],
    "toke.com":        [_imap("imap.mail.com", 993)],
    "tokyo.com":       [_imap("imap.mail.com", 993)],
    "toothfairy.com":  [_imap("imap.mail.com", 993)],
    "tvstar.com":      [_imap("imap.mail.com", 993)],
    "umpire.com":      [_imap("imap.mail.com", 993)],
    "uymail.com":      [_imap("imap.mail.com", 993)],
    "wallet.com":      [_imap("imap.mail.com", 993)],
    "webname.com":     [_imap("imap.mail.com", 993)],
    "weirdness.com":   [_imap("imap.mail.com", 993)],
    "who.net":         [_imap("imap.mail.com", 993)],
    "whoever.com":     [_imap("imap.mail.com", 993)],
    "winning.com":     [_imap("imap.mail.com", 993)],
    "witty.com":       [_imap("imap.mail.com", 993)],
    "worker.com":      [_imap("imap.mail.com", 993)],
    "workmail.com":    [_imap("imap.mail.com", 993)],
    "writeme.com":     [_imap("imap.mail.com", 993)],
    "yours.com":       [_imap("imap.mail.com", 993)],

    # GMX variants
    "gmx.com":   [_imap("imap.gmx.com", 993, 1), _pop("pop.gmx.com",  995, 2)],
    "gmx.us":    [_imap("imap.gmx.com", 993)],
    "gmx.ca":    [_imap("imap.gmx.com", 993)],
    "gmx.cn":    [_imap("imap.gmx.com", 993)],
    "gmx.co.in": [_imap("imap.gmx.com", 993)],
    "gmx.co.uk": [_imap("imap.gmx.com", 993)],
    "gmx.com.br":[_imap("imap.gmx.com", 993)],
    "gmx.com.my":[_imap("imap.gmx.com", 993)],
    "gmx.com.tr":[_imap("imap.gmx.com", 993)],
    "gmx.es":    [_imap("imap.gmx.com", 993)],
    "gmx.fr":    [_imap("imap.gmx.com", 993)],
    "gmx.hk":    [_imap("imap.gmx.com", 993)],
    "gmx.ie":    [_imap("imap.gmx.com", 993)],
    "gmx.it":    [_imap("imap.gmx.com", 993)],
    "gmx.li":    [_imap("imap.gmx.com", 993)],
    "gmx.ph":    [_imap("imap.gmx.com", 993)],
    "gmx.pt":    [_imap("imap.gmx.com", 993)],
    "gmx.ru":    [_imap("imap.gmx.com", 993)],
    "gmx.se":    [_imap("imap.gmx.com", 993)],
    "gmx.sg":    [_imap("imap.gmx.com", 993)],
    "gmx.tm":    [_imap("imap.gmx.com", 993)],
    "gmx.tw":    [_imap("imap.gmx.com", 993)],
    "gmx.net":   [_imap("imap.gmx.net", 993, 1), _pop("pop.gmx.net",  995, 2)],
    "gmx.de":    [_imap("imap.gmx.net", 993)],
    "gmx.at":    [_imap("imap.gmx.net", 993)],
    "gmx.biz":   [_imap("imap.gmx.net", 993)],
    "gmx.ch":    [_imap("imap.gmx.net", 993)],
    "gmx.eu":    [_imap("imap.gmx.net", 993)],
    "gmx.info":  [_imap("imap.gmx.net", 993)],
    "gmx.org":   [_imap("imap.gmx.net", 993)],
    "gmx-topmail.de":[_imap("imap.gmx.net", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # 1&1 / IONOS family
    # ══════════════════════════════════════════════════════════════════════════
    "1and1.co.uk":  [_imap("imap.1und1.de", 993)],
    "1and1.com":    [_imap("imap.1und1.de", 993)],
    "1and1.de":     [_imap("imap.1und1.de", 993)],
    "1and1.es":     [_imap("imap.1und1.de", 993)],
    "1and1.fr":     [_imap("imap.1und1.de", 993)],
    "1und1.de":     [_imap("imap.1und1.de", 993)],
    "online.de":    [_imap("imap.1und1.de", 993)],
    "go4more.de":   [_imap("imap.1und1.de", 993)],
    "kundenserver.de":[_imap("imap.1und1.de", 993)],
    "onlinehome.de":[_imap("imap.1und1.de", 993)],
    "schlund.de":   [_imap("imap.1und1.de", 993)],
    "sofort-start.de":[_imap("imap.1und1.de", 993)],
    "sofort-surf.de":[_imap("imap.1und1.de", 993)],
    "sofortstart.de":[_imap("imap.1und1.de", 993)],
    "sofortsurf.de":[_imap("imap.1und1.de", 993)],
    "1blu.de":      [_imap("imap.1blu.de",  993)],
    "goneo.de":     [_imap("imap.goneo.de", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # GERMAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "web.de":       [_imap("imap.web.de",              993, 1), _pop("pop3.web.de",            995, 2)],
    "email.de":     [_imap("imap.web.de",              993)],
    "exmail.de":    [_imap("imap.web.de",              993)],
    "freakmail.de": [_imap("imap.web.de",              993)],
    "t-online.de":  [_imap("secureimap.t-online.de",   993, 1)],
    "freenet.de":   [_imap("mx.freenet.de",            993)],
    "arcor.de":     [_imap("imap.arcor.de",            993)],
    "arcormail.de": [_imap("imap.arcor.de",            993)],
    "unitybox.de":  [_imap("imap.unitybox.de",         993, 1), _imap("mail.unitybox.de", 993, 2)],
    "kabelmail.de": [_imap("imap.kabelmail.de",        993, 1), _pop("pop3.kabelmail.de", 995, 2)],
    "kabelmail":    [_imap("imap.kabelmail.de",        993)],
    "kabelbw.de":   [_imap("imap.kabelbw.de",          993)],
    "berlin.de":    [_pop("pop3.berlin.de",            993)],
    "hamburg.de":   [_imap("mail2.hamburg.de",         993)],
    "alice.de":     [_imap("imap.alice.de",            993)],
    "alice-dsl.de": [_imap("mail.o2mail.de",           993)],
    "alice-dsl.net":[_imap("mail.o2mail.de",           993)],
    "o2mail.de":    [_imap("imap.o2mail.de",           993)],
    "o2online.de":  [_imap("imap.o2mail.de",           993)],
    "loop.de":      [_imap("imap.o2mail.de",           993)],
    "hanse.net":    [_imap("imap.o2mail.de",           993)],
    "genion.de":    [_imap("imap.o2mail.de",           993)],
    "epost.de":     [_imap("mail.epost.de",            993)],
    "mail.de":      [_imap("imap.mail.de",             993)],
    "firemail.de":  [_imap("firemail.de",              143)],
    "cityweb.de":   [_imap("mail.cityweb.de",          993)],
    "cneweb.de":    [_imap("mx.versatel.de",           143)],
    "foni.net":     [_imap("mx.versatel.de",           143)],
    "gelsennet.de": [_imap("mx.versatel.de",           143)],
    "ruhrnet-online.de":[_imap("mx.versatel.de",       143)],
    "telebel.de":   [_imap("mx.versatel.de",           143)],
    "telelev.de":   [_imap("mx.versatel.de",           143)],
    "versanet.de":  [_imap("mx.versatel.de",           143)],
    "versatel.de":  [_imap("imap4.versatel.de",        993, 1), _imap("mx.versatel.de", 143, 2)],
    "strato.de":    [_imap("imap.strato.de",           993)],
    "rzone.de":     [_imap("imap.strato.de",           993)],
    "netcologne.de":[_imap("imap.netcologne.de",       993)],
    "osnanet.de":   [_imap("imap.osnanet.de",          993)],
    "swbmail.de":   [_imap("imap.swbmail.de",          993)],
    "nord-com.net": [_imap("imap.swbmail.de",          993)],
    "surfeu.de":    [_imap("mail.surfeu.de",           993)],
    "vr-web.de":    [_imap("mail.vr-web.de",           993)],
    "uni.de":       [_imap("mail.uni.de",              993)],
    "smart-mail":   [_imap("imap.smart-mail.de",       993)],
    "eclipso":      [_imap("mail.eclipso.de",          993)],
    "ewe.net":      [_pop("pop.ewe.net",               995)],
    "ewetel.de":    [_pop("pop.ewe.net",               995, 1), _pop("pop3s-1.ewetel.net", 995, 2)],
    "ewetel.net":   [_pop("pop3s-1.ewetel.net",        995)],
    "vodafone.de":  [_imap("imap.vodafone.de",         993)],
    "vodafone.net": [_imap("imap.vodafone.de",         993)],
    "ispgateway.de":[_imap("sslmailpool.ispgateway.de",993)],
    "htp-tel.de":   [_imap("mail.htp-tel.de",          993)],
    "ish.de":       [_imap("imap.ish.de",              993)],
    "nexgo.de":     [_imap("imap.nexgo.de",            993)],
    "infovilla.de": [_imap("imap.infovilla.de",        993)],
    "2-teach.de":   [_imap("imap.2-teach.de",          993)],
    "fps-ingolstadt.de":[_imap("imap.fps-ingolstadt.de",993)],
    "uni-muenster.de":[_imap("imap.uni-muenster.de",   993)],
    "tu-berlin.de": [_imap("mailbox.tu-berlin.de",     993)],
    "fvo-group.de": [_imap("imap.fvo-group.de",        993)],
    "ssv-schwaebischhall.de":[_imap("imap.ssv-schwaebischhall.de", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # FRENCH PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "laposte.net":   [_imap("imap.laposte.net",  993)],
    "free.fr":       [_imap("imap.free.fr",      993, 1), _pop("pop.free.fr",   995, 2)],
    "orange.fr":     [_imap("imap.orange.fr",    993, 1), _pop("pop.orange.fr", 995, 2)],
    "wanadoo.fr":    [_imap("imap.orange.fr",    993)],
    "sfr.fr":        [_imap("imap.sfr.fr",       993)],
    "neuf.fr":       [_imap("imap.sfr.fr",       993)],
    "club-internet.fr":[_imap("imap.sfr.fr",     993)],
    "bbox.fr":       [_imap("imap.bbox.fr",      993)],
    "auverfrance.fr":[_imap("imap.auverfrance.fr",993)],
    "ac-amiens.fr":  [_imap("imap.ac-amiens.fr", 993)],
    "uversa.fr":     [_imap("imap.uversa.fr",    993)],
    "btam-fr.com":   [_imap("imap.btam-fr.com",  993)],
    "reconditionne-a-neuf.fr":[_imap("imap.reconditionne-a-neuf.fr",993)],

    # ══════════════════════════════════════════════════════════════════════════
    # ITALIAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "libero.it":   [_imap("imapmail.libero.it",143, 1)],
    "inwind.it":   [_imap("imapmail.libero.it",143)],
    "blu.it":      [_imap("imapmail.libero.it",143)],
    "iol.it":      [_imap("imapmail.libero.it",143)],
    "virgilio.it": [_imap("imap.virgilio.it",  993)],
    "alice.it":    [_imap("in.alice.it",       143)],
    "tiscali.it":  [_imap("imap.tiscali.it",   993)],
    "tiscali.net": [_imap("imap.tiscali.it",   993)],
    "tiscali.co.uk":[_imap("imap.tiscali.co.uk",993)],
    "tin.it":      [_imap("imap.tin.it",       993)],
    "arubapec.it": [_imap("imaps.pec.aruba.it",993)],
    "gigapec.it":  [_imap("imaps.pec.aruba.it",993)],
    "ingpec.eu":   [_imap("imaps.pec.aruba.it",993)],
    "mypec.eu":    [_imap("imaps.pec.aruba.it",993)],
    "pec.it":      [_imap("imaps.pec.aruba.it",993)],
    "email.it":    [_imap("imapmail.email.it", 993)],
    "studenti.univr.it":[_imap("univr.mail.cineca.it",993)],

    # ══════════════════════════════════════════════════════════════════════════
    # SPANISH PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "terra.es":  [_imap("imap4.terra.es", 143)],

    # ══════════════════════════════════════════════════════════════════════════
    # DUTCH PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "ziggo.nl":    [_pop("pop.ziggo.nl",     110)],
    "home.nl":     [_pop("pop.ziggo.nl",     110)],
    "casema.nl":   [_pop("pop.ziggo.nl",     110)],
    "quicknet.nl": [_pop("pop.ziggo.nl",     110)],
    "chello.nl":   [_pop("pop3.upcmail.nl",  110)],
    "upcmail.nl":  [_pop("pop3.upcmail.nl",  110)],
    "kpnmail.nl":  [_imap("imap.kpnmail.nl", 993)],
    "xs4all.nl":   [_imap("imap.xs4all.nl",  993)],
    "telfort.nl":  [_imap("imap.telfort.nl", 993)],
    "online.nl":   [_imap("imap.online.nl",  993)],
    "tele2.nl":    [_imap("imap.tele2.nl",   993)],
    "kliksafe.nl": [_imap("imap.kliksafe.nl",993)],
    "freeler.nl":  [_imap("imap.freeler.nl", 993)],
    "zeelandnet.nl":[_imap("mail.zeelandnet.nl",993)],
    "bloemkool.org":[_imap("imap.bloemkool.org",993)],

    # ══════════════════════════════════════════════════════════════════════════
    # BELGIAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "telenet.be":  [_imap("imap.telenet.be",  993)],
    "proximus.be": [_imap("imap.proximus.be", 993)],
    "belgacom.net":[_imap("imap.proximus.be", 993)],
    "skynet.be":   [_imap("imap.proximus.be", 993)],
    "kidcity.be":  [_imap("imap.proximus.be", 993)],
    "scarlet.be":  [_imap("imap.scarlet.be",  993)],

    # ══════════════════════════════════════════════════════════════════════════
    # AUSTRIAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "a1.net":    [_imap("securemail.a1.net",  993)],
    "aon.at":    [_imap("securemail.a1.net",  993)],
    "chello.at": [_imap("mail.upcmail.at",    993)],
    "utanet.at": [_imap("mail.utanet.at",     993)],
    "inode.at":  [_imap("mail.inode.at",      993)],

    # ══════════════════════════════════════════════════════════════════════════
    # SWISS PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "bluewin.ch":  [_imap("imaps.bluewin.ch",  993)],
    "bluemail.ch": [_imap("imaps.bluewin.ch",  993)],
    "hispeed.ch":  [_imap("imap.hispeed.ch",   993)],
    "swissonline.ch":[_imap("imap.hispeed.ch", 993)],
    "sunrise.ch":  [_imap("imap.sunrise.ch",   993)],
    "freesurf.ch": [_imap("imap.sunrise.ch",   993)],
    "gmx.ch":      [_imap("imap.gmx.net",      993)],
    "mymail.ch":   [_imap("mail.mymail.ch",    993)],
    "vtxmail.ch":  [_imap("smtp.vtxmail.ch",   993)],
    "fesz.ch":     [_imap("imap.fesz.ch",      993)],

    # ══════════════════════════════════════════════════════════════════════════
    # DANISH PROVIDERS (Telenor / others)
    # ══════════════════════════════════════════════════════════════════════════
    "1031.inord.dk":   [_imap("mail.telenor.dk", 143)],
    "123mail.dk":      [_imap("mail.telenor.dk", 143)],
    "12fuel.dk":       [_imap("mail.telenor.dk", 143)],
    "12mail.dk":       [_imap("mail.telenor.dk", 143)],
    "12move.dk":       [_imap("mail.telenor.dk", 143)],
    "2senior.dk":      [_imap("mail.telenor.dk", 143)],
    "anarki.dk":       [_imap("mail.telenor.dk", 143)],
    "anderledes.dk":   [_imap("mail.telenor.dk", 143)],
    "begavet.dk":      [_imap("mail.telenor.dk", 143)],
    "bitnisse.dk":     [_imap("mail.telenor.dk", 143)],
    "city.dk":         [_imap("mail.telenor.dk", 143)],
    "cool.dk":         [_imap("mail.telenor.dk", 143)],
    "cyberdude.dk":    [_imap("mail.telenor.dk", 143)],
    "cyberjunkie.dk":  [_imap("mail.telenor.dk", 143)],
    "dk-online.dk":    [_imap("mail.telenor.dk", 143)],
    "dk2net.dk":       [_imap("mail.telenor.dk", 143)],
    "elinstallatoer.dk":[_imap("mail.telenor.dk",143)],
    "elsker.dk":       [_imap("mail.telenor.dk", 143)],
    "elvis.dk":        [_imap("mail.telenor.dk", 143)],
    "email.dk":        [_imap("mail.telenor.dk", 143)],
    "fald.dk":         [_imap("mail.telenor.dk", 143)],
    "fedt.dk":         [_imap("mail.telenor.dk", 143)],
    "feminin.dk":      [_imap("mail.telenor.dk", 143)],
    "film.dk":         [_imap("mail.telenor.dk", 143)],
    "forening.dk":     [_imap("mail.telenor.dk", 143)],
    "gadefejer.dk":    [_imap("mail.telenor.dk", 143)],
    "gason.dk":        [_imap("mail.telenor.dk", 143)],
    "grin.dk":         [_imap("mail.telenor.dk", 143)],
    "grov.dk":         [_imap("mail.telenor.dk", 143)],
    "hardworking.dk":  [_imap("mail.telenor.dk", 143)],
    "heaven.dk":       [_imap("mail.telenor.dk", 143)],
    "hemmelig.dk":     [_imap("mail.telenor.dk", 143)],
    "huleboer.dk":     [_imap("mail.telenor.dk", 143)],
    "image.dk":        [_imap("mail.telenor.dk", 143)],
    "inbound.dk":      [_imap("mail.telenor.dk", 143)],
    "indbakke.dk":     [_imap("mail.telenor.dk", 143)],
    "infile.dk":       [_imap("mail.telenor.dk", 143)],
    "info.dk":         [_imap("mail.telenor.dk", 143)],
    "io.dk":           [_imap("mail.telenor.dk", 143)],
    "it.dk":           [_imap("mail.telenor.dk", 143)],
    "jyde.dk":         [_imap("mail.telenor.dk", 143)],
    "klog.dk":         [_imap("mail.telenor.dk", 143)],
    "knus.dk":         [_imap("mail.telenor.dk", 143)],
    "krudt.dk":        [_imap("mail.telenor.dk", 143)],
    "kulturel.dk":     [_imap("mail.telenor.dk", 143)],
    "larsen.dk":       [_imap("mail.telenor.dk", 143)],
    "lazy.dk":         [_imap("mail.telenor.dk", 143)],
    "lystig.dk":       [_imap("mail.telenor.dk", 143)],
    "mail.dia.dk":     [_imap("mail.telenor.dk", 143)],
    "mail.dk":         [_pop("pop3.mail.dk",     110)],
    "mail.telenor.dk": [_imap("mail.telenor.dk", 143)],
    "maskulin.dk":     [_imap("mail.telenor.dk", 143)],
    "min-postkasse.dk":[_imap("mail.telenor.dk", 143)],
    "mobil.dk":        [_imap("mail.telenor.dk", 143)],
    "musling.dk":      [_imap("mail.telenor.dk", 143)],
    "natteliv.dk":     [_imap("mail.telenor.dk", 143)],
    "netbruger.dk":    [_imap("mail.telenor.dk", 143)],
    "pedal.dk":        [_imap("mail.telenor.dk", 143)],
    "pengemand.dk":    [_imap("mail.telenor.dk", 143)],
    "pokerface.dk":    [_imap("mail.telenor.dk", 143)],
    "post.cybercity.dk":[_imap("mail.telenor.dk",143)],
    "post.dia.dk":     [_imap("mail.telenor.dk", 143)],
    "postman.dk":      [_imap("mail.telenor.dk", 143)],
    "privatmail.dk":   [_imap("mail.telenor.dk", 143)],
    "privat.dia.dk":   [_imap("mail.telenor.dk", 143)],
    "quake.dk":        [_imap("mail.telenor.dk", 143)],
    "ready.dk":        [_imap("mail.telenor.dk", 143)],
    "secret.dk":       [_imap("mail.telenor.dk", 143)],
    "sleepy.dk":       [_imap("mail.telenor.dk", 143)],
    "sporty.dk":       [_imap("mail.telenor.dk", 143)],
    "superbruger.dk":  [_imap("mail.telenor.dk", 143)],
    "talent.dk":       [_imap("mail.telenor.dk", 143)],
    "tanke.dk":        [_imap("mail.telenor.dk", 143)],
    "taxidriver.dk":   [_imap("mail.telenor.dk", 143)],
    "teens.dk":        [_imap("mail.telenor.dk", 143)],
    "teknik.dk":       [_imap("mail.telenor.dk", 143)],
    "tjekket.dk":      [_imap("mail.telenor.dk", 143)],
    "traceroute.dk":   [_imap("mail.telenor.dk", 143)],
    "tv.dk":           [_imap("mail.telenor.dk", 143)],
    "ugenstilbud.dk":  [_imap("mail.telenor.dk", 143)],
    "ungdom.dk":       [_imap("mail.telenor.dk", 143)],
    "video.dk":        [_imap("mail.telenor.dk", 143)],
    "vip.cybercity.dk":[_imap("mail.telenor.dk", 143)],
    "vittig.dk":       [_imap("mail.telenor.dk", 143)],
    "wol.dk":          [_imap("mail.telenor.dk", 143)],
    "worldonline.dk":  [_imap("mail.telenor.dk", 143)],
    "jubii.dk":        [_imap("mail.jubii.dk",   143)],
    "ofir.dk":         [_imap("mail.ofir.dk",    143)],
    "gigahost.dk":     [_imap("mail.gigahost.dk",993)],
    "waoomail.dk":     [_imap("imap.waoomail.dk",993)],

    # ══════════════════════════════════════════════════════════════════════════
    # SCANDINAVIAN (SE / NO / FI)
    # ══════════════════════════════════════════════════════════════════════════
    "tele2.se":    [_imap("imap.tele2.se",     993)],
    "telia.com":   [_imap("imap.telia.com",    993)],
    "spray.se":    [_imap("imap.spray.se",     993)],
    "online.no":   [_imap("imap.online.no",    993)],
    "sensur.no":   [_imap("imap.sensur.no",    993)],
    "webhuset.no": [_imap("imap.webhuset.no",  993)],
    "1337.no":     [_imap("imap.1337.no",      993)],
    "elisanet.fi": [_imap("imap.elisanet.fi",  993)],
    "kolumbus.fi": [_imap("imap.kolumbus.fi",  993)],
    "alkebratt.se":[_imap("imap.alkebratt.se", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # UK PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "btinternet.com":  [_imap("mail.btinternet.com",  993)],
    "btopenworld.com": [_imap("mail.btinternet.com",  993)],
    "talk21.com":      [_imap("mail.btinternet.com",  993)],
    "virginmedia.com": [_imap("imap.virginmedia.com", 993, 1), _pop("pop.virginmedia.com", 995, 2)],
    "virgin.net":      [_imap("imap4.virgin.net",     993)],
    "sky.com":         [_imap("imap.tools.sky.com",   993)],
    "talktalk.net":    [_imap("imap.talktalk.net",    993)],
    "blueyonder.co.uk":[_imap("imap.blueyonder.co.uk",993)],
    "homechoice.co.uk":[_imap("imap.homechoice.co.uk",993)],
    "tinyworld.co.uk": [_imap("imap.tinyworld.co.uk", 993)],
    "dsl.pipex.com":   [_imap("imap.dsl.pipex.com",   993)],
    "screaming.net":   [_imap("imap.screaming.net",   993)],
    "ethicdigital.co.uk":[_imap("imap.ethicdigital.co.uk",993)],

    # ══════════════════════════════════════════════════════════════════════════
    # POLISH PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "onet.pl":    [_pop("pop3.poczta.onet.pl",  995)],
    "onet.eu":    [_pop("pop3.poczta.onet.pl",  995)],
    "poczta.onet.pl":[_pop("pop3.poczta.onet.pl",995)],
    "poczta.onet.eu":[_pop("pop3.poczta.onet.pl",995)],
    "amorki.pl":  [_pop("pop3.poczta.onet.pl",  995)],
    "autograf.pl":[_pop("pop3.poczta.onet.pl",  995)],
    "buziaczek.pl":[_pop("pop3.poczta.onet.pl", 995)],
    "op.pl":      [_pop("pop3.poczta.onet.pl",  995)],
    "republika.pl":[_pop("pop3.poczta.onet.pl", 995)],
    "vp.pl":      [_pop("pop3.poczta.onet.pl",  995)],
    "poczta.fm":  [_pop("pop3.poczta.onet.pl",  995)],
    "o2.pl":      [_pop("poczta.o2.pl",         995)],
    "go2.pl":     [_pop("poczta.o2.pl",         995)],
    "prokonto.pl":[_pop("poczta.o2.pl",         995)],
    "tlen.pl":    [_pop("poczta.o2.pl",         995)],
    "wp.pl":      [_imap("imap.wp.pl",          993)],
    "wp.eu":      [_imap("imap.wp.eu",          993)],
    "gazeta.pl":  [_imap("imap.gazeta.pl",      993)],
    "interia.pl": [_imap("imap.interia.pl",     993)],
    "neostrada.pl":[_imap("imap.neostrada.pl",  993)],
    "konto.pl":   [_imap("imap.konto.pl",       993)],

    # ══════════════════════════════════════════════════════════════════════════
    # CZECH PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "seznam.cz":    [_imap("imap.seznam.cz",      993)],
    "email.cz":     [_imap("imap.seznam.cz",      993)],
    "post.cz":      [_imap("imap.seznam.cz",      993)],
    "spoluzaci.cz": [_imap("imap.seznam.cz",      993)],
    "centrum.cz":   [_imap("imap.centrum.cz",     993)],
    "atlas.cz":     [_imap("imap.atlas.cz",       993)],
    "volny.cz":     [_imap("imap.volny.cz",       993)],
    "tiscali.cz":   [_pop("pop3.mail.tiscali.cz", 110)],
    "wo.cz":        [_pop("pop3.mail.tiscali.cz", 110)],
    "worldmail.cz": [_pop("pop3.mail.tiscali.cz", 110)],
    "worldonline.cz":[_pop("pop3.mail.tiscali.cz",110)],
    "internetserver.cz":[_imap("imap.gransy.com", 993)],
    "gransy.com":   [_imap("imap.gransy.com",     993)],
    "smtp.cz":      [_imap("email.active24.com",  993)],
    "active24.com": [_imap("email.active24.com",  993)],
    "thinline.cz":  [_imap("mail.cesky-hosting.cz",993)],
    "hlinecko.cz":  [_imap("imap.hlinecko.cz",   993)],
    "o2.cz":        [_imap("imap.o2.cz",          993)],

    # ══════════════════════════════════════════════════════════════════════════
    # SLOVAK PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "centrum.sk": [_imap("imap.centrum.sk",  993)],
    "azet.sk":    [_imap("imap.azet.sk",     993)],
    "pobox.sk":   [_imap("imap.pobox.sk",    993)],
    "post.sk":    [_imap("imap.post.sk",     993)],
    "zoznam.sk":  [_imap("imap.zoznam.sk",   993)],

    # ══════════════════════════════════════════════════════════════════════════
    # RUSSIAN / CIS PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "mail.ru":    [_imap("imap.mail.ru",      993, 1), _pop("pop.mail.ru",  995, 2)],
    "inbox.ru":   [_imap("imap.mail.ru",      993)],
    "bk.ru":      [_imap("imap.mail.ru",      993)],
    "list.ru":    [_imap("imap.mail.ru",      993)],
    "corp.mail.ru":[_imap("imap.mail.ru",     993)],
    "rambler.ru": [_imap("mail.rambler.ru",   993)],
    "yandex.com": [_imap("imap.yandex.com",   993, 1), _pop("pop.yandex.com", 995, 2)],
    "yandex.ru":  [_imap("imap.yandex.com",   993)],
    "yandex.by":  [_imap("imap.yandex.com",   993)],
    "yandex.kz":  [_imap("imap.yandex.com",   993)],
    "yandex.net": [_imap("imap.yandex.com",   993)],
    "yandex.ua":  [_imap("imap.yandex.com",   993)],
    "ya.ru":      [_imap("imap.yandex.com",   993)],
    "narod.ru":   [_imap("imap.yandex.com",   993)],
    "germany.ru": [_imap("imap.germany.ru",   993)],
    "60.ru":      [_imap("imap.60.ru",        993)],

    # ══════════════════════════════════════════════════════════════════════════
    # UKRAINIAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "mail.ua":   [_imap("imap.mail.ua",    993)],
    "i.ua":      [_imap("imap.i.ua",       993)],
    "meta.ua":   [_imap("imap.meta.ua",    993)],
    "ukr.com":   [_imap("imap.ukr.com",    993)],
    "ex.ua":     [_imap("imap.ex.ua",      993)],
    "rambler.ua":[_imap("imap.rambler.ua", 993)],
    "bigmir.net":[_imap("imap.bigmir.net", 993)],
    "ukr.net":   [_imap("imap.ukr.net",    993)],

    # ══════════════════════════════════════════════════════════════════════════
    # CHINESE PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "163.com":     [_imap("imap.163.com",      993)],
    "126.com":     [_imap("imap.126.com",      993)],
    "vip.126.com": [_imap("imap.126.com",      993)],
    "vip.163.com": [_imap("imap.vip.163.com",  993)],
    "yeah.net":    [_imap("imap.yeah.net",     993)],
    "vip.sina.com":[_imap("imap.sina.com",     993)],
    "sina.com":    [_imap("imap.sina.com",     993)],
    "sina.com.cn": [_imap("imap.sina.com.cn",  993)],
    "sina.cn":     [_imap("imap.sina.cn",      993)],
    "sohu.com":    [_imap("imap.sohu.com",     993)],
    "sogou.com":   [_imap("imap.sogou.com",    993)],
    "tom.com":     [_imap("imap.tom.com",      993)],
    "189.cn":      [_imap("imap.189.cn",       993)],
    "139.com":     [_imap("imap.139.com",      993)],
    "21cn.com":    [_imap("imap.21cn.com",     993)],
    "china.com":   [_imap("imap.china.com",    993)],
    "qq.com":      [_imap("imap.qq.com",       993)],
    "aliyun.com":  [_imap("imap.aliyun.com",   993)],
    "188.com":     [_imap("imap.188.com",      993)],
    "wo.com.cn":   [_imap("imap.wo.com.cn",    993)],
    "chinacnd.com":[_imap("imap.chinacnd.com", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # JAPANESE PROVIDERS (plala.or.jp subdomains + others)
    # ══════════════════════════════════════════════════════════════════════════
    "abc.plala.or.jp":      [_pop("abc.mail.plala.or.jp",     110)],
    "agate.plala.or.jp":    [_pop("agate.mail.plala.or.jp",   110)],
    "amber.plala.or.jp":    [_pop("amber.mail.plala.or.jp",   110)],
    "aqua.plala.or.jp":     [_pop("aqua.mail.plala.or.jp",    110)],
    "ballade.plala.or.jp":  [_pop("ballade.mail.plala.or.jp", 110)],
    "beige.plala.or.jp":    [_pop("beige.mail.plala.or.jp",   110)],
    "blue.plala.or.jp":     [_pop("blue.mail.plala.or.jp",    110)],
    "bpost.plala.or.jp":    [_pop("bpost.mail.plala.or.jp",   110)],
    "brown.plala.or.jp":    [_pop("brown.mail.plala.or.jp",   110)],
    "cameo.plala.or.jp":    [_pop("cameo.mail.plala.or.jp",   110)],
    "cmail.plala.or.jp":    [_pop("cmail.mail.plala.or.jp",   110)],
    "cocoa.plala.or.jp":    [_pop("cocoa.mail.plala.or.jp",   110)],
    "coda.plala.or.jp":     [_pop("coda.mail.plala.or.jp",    110)],
    "courante.plala.or.jp": [_pop("courante.mail.plala.or.jp",110)],
    "cpost.plala.or.jp":    [_pop("cpost.mail.plala.or.jp",   110)],
    "cream.plala.or.jp":    [_pop("cream.mail.plala.or.jp",   110)],
    "dance.plala.or.jp":    [_pop("dance.mail.plala.or.jp",   110)],
    "dmail.plala.or.jp":    [_pop("dmail.mail.plala.or.jp",   110)],
    "ebony.plala.or.jp":    [_pop("ebony.mail.plala.or.jp",   110)],
    "email.plala.or.jp":    [_pop("email.mail.plala.or.jp",   110)],
    "fantasy.plala.or.jp":  [_pop("fantasy.mail.plala.or.jp", 110)],
    "fmail.plala.or.jp":    [_pop("fmail.mail.plala.or.jp",   110)],
    "grape.plala.or.jp":    [_pop("grape.mail.plala.or.jp",   110)],
    "imail.plala.or.jp":    [_pop("imail.mail.plala.or.jp",   110)],
    "indigo.plala.or.jp":   [_pop("indigo.mail.plala.or.jp",  110)],
    "ivory.plala.or.jp":    [_pop("ivory.mail.plala.or.jp",   110)],
    "jade.plala.or.jp":     [_pop("jade.mail.plala.or.jp",    110)],
    "jmail.plala.or.jp":    [_pop("jmail.mail.plala.or.jp",   110)],
    "khaki.plala.or.jp":    [_pop("khaki.mail.plala.or.jp",   110)],
    "kmail.plala.or.jp":    [_pop("kmail.mail.plala.or.jp",   110)],
    "lapis.plala.or.jp":    [_pop("lapis.mail.plala.or.jp",   110)],
    "lemon.plala.or.jp":    [_pop("lemon.mail.plala.or.jp",   110)],
    "lilac.plala.or.jp":    [_pop("lilac.mail.plala.or.jp",   110)],
    "lime.plala.or.jp":     [_pop("lime.mail.plala.or.jp",    110)],
    "minuet.plala.or.jp":   [_pop("minuet.mail.plala.or.jp",  110)],
    "navy.plala.or.jp":     [_pop("navy.mail.plala.or.jp",    110)],
    "olive.plala.or.jp":    [_pop("olive.mail.plala.or.jp",   110)],
    "opal.plala.or.jp":     [_pop("opal.mail.plala.or.jp",    110)],
    "orchid.plala.or.jp":   [_pop("orchid.mail.plala.or.jp",  110)],
    "palette.plala.or.jp":  [_pop("palette.mail.plala.or.jp", 110)],
    "polka.plala.or.jp":    [_pop("polka.mail.plala.or.jp",   110)],
    "rainbow.plala.or.jp":  [_pop("rainbow.mail.plala.or.jp", 110)],
    "rmail.plala.or.jp":    [_pop("rmail.mail.plala.or.jp",   110)],
    "rondo.plala.or.jp":    [_pop("rondo.mail.plala.or.jp",   110)],
    "rose.plala.or.jp":     [_pop("rose.mail.plala.or.jp",    110)],
    "rouge.plala.or.jp":    [_pop("rouge.mail.plala.or.jp",   110)],
    "ruby.plala.or.jp":     [_pop("ruby.mail.plala.or.jp",    110)],
    "serenade.plala.or.jp": [_pop("serenade.mail.plala.or.jp",110)],
    "silk.plala.or.jp":     [_pop("silk.mail.plala.or.jp",    110)],
    "silver.plala.or.jp":   [_pop("silver.mail.plala.or.jp",  110)],
    "sky.plala.or.jp":      [_pop("sky.mail.plala.or.jp",     110)],
    "smail.plala.or.jp":    [_pop("smail.mail.plala.or.jp",   110)],
    "snow.plala.or.jp":     [_pop("snow.mail.plala.or.jp",    110)],
    "sonata.plala.or.jp":   [_pop("sonata.mail.plala.or.jp",  110)],
    "suite.plala.or.jp":    [_pop("suite.mail.plala.or.jp",   110)],
    "symphony.plala.or.jp": [_pop("symphony.mail.plala.or.jp",110)],
    "taupe.plala.or.jp":    [_pop("taupe.mail.plala.or.jp",   110)],
    "tmail.plala.or.jp":    [_pop("tmail.mail.plala.or.jp",   110)],
    "topaz.plala.or.jp":    [_pop("topaz.mail.plala.or.jp",   110)],
    "trio.plala.or.jp":     [_pop("trio.mail.plala.or.jp",    110)],
    "violet.plala.or.jp":   [_pop("violet.mail.plala.or.jp",  110)],
    "vmail.plala.or.jp":    [_pop("vmail.mail.plala.or.jp",   110)],
    "waltz.plala.or.jp":    [_pop("waltz.mail.plala.or.jp",   110)],
    "wave.plala.or.jp":     [_pop("wave.mail.plala.or.jp",    110)],
    "wine.plala.or.jp":     [_pop("wine.mail.plala.or.jp",    110)],
    "wmail.plala.or.jp":    [_pop("wmail.mail.plala.or.jp",   110)],
    "xmail.plala.or.jp":    [_pop("xmail.mail.plala.or.jp",   110)],
    "xpost.plala.or.jp":    [_pop("xpost.mail.plala.or.jp",   110)],
    "xp.wind.jp":           [_imap("xp.wind.jp",              110)],
    "yellow.plala.or.jp":   [_pop("yellow.mail.plala.or.jp",  110)],
    "ymail.plala.or.jp":    [_pop("ymail.mail.plala.or.jp",   110)],
    "ypost.plala.or.jp":    [_pop("ypost.mail.plala.or.jp",   110)],
    "zmail.plala.or.jp":    [_pop("zmail.mail.plala.or.jp",   110)],

    # Wind / Gunmanet subdomains
    "bay.wind.ne.jp":        [_pop("bay.wind.ne.jp",  110)],
    "bay.gunmanet.ne.jp":    [_pop("bay.wind.ne.jp",  110)],
    "bay.gunmanet.or.jp":    [_pop("bay.wind.ne.jp",  110)],
    "bay.wind.co.jp":        [_pop("bay.wind.ne.jp",  110)],
    "bay.wind.jp":           [_pop("bay.wind.ne.jp",  110)],
    "co1.wind.ne.jp":        [_pop("co1.wind.ne.jp",  110)],
    "co1.wind.jp":           [_pop("co1.wind.ne.jp",  110)],
    "co2.wind.ne.jp":        [_pop("co2.wind.ne.jp",  110)],
    "co2.wind.jp":           [_pop("co2.wind.ne.jp",  110)],
    "co3.wind.ne.jp":        [_pop("co3.wind.ne.jp",  110)],
    "co3.wind.jp":           [_pop("co3.wind.ne.jp",  110)],
    "dan.wind.ne.jp":        [_pop("dan.wind.ne.jp",  110)],
    "dan.gunmanet.ne.jp":    [_pop("dan.wind.ne.jp",  110)],
    "dan.gunmanet.or.jp":    [_pop("dan.wind.ne.jp",  110)],
    "dan.wind.co.jp":        [_pop("dan.wind.ne.jp",  110)],
    "dan.wind.jp":           [_pop("dan.wind.ne.jp",  110)],
    "k1.gunmanet.ne.jp":     [_pop("kl.wind.ne.jp",   110)],
    "k1.gunmanet.or.jp":     [_pop("kl.wind.ne.jp",   110)],
    "k1.wind.jp":            [_pop("kl.wind.ne.jp",   110)],
    "kl.gunmanet.ne.jp":     [_pop("kl.wind.ne.jp",   110)],
    "kl.gunmanet.or.jp":     [_pop("kl.wind.ne.jp",   110)],
    "kl.wind.jp":            [_pop("kl.wind.ne.jp",   110)],
    "mail.gunmanet.jp":      [_pop("mail.wind.ne.jp", 110)],
    "mail.gunmanet.ne.jp":   [_pop("mail.wind.ne.jp", 110)],
    "mail.gunmanet.or.jp":   [_pop("mail.wind.ne.jp", 110)],
    "mail.wind.co.jp":       [_pop("mail.wind.ne.jp", 110)],
    "mail.wind.jp":          [_pop("mail.wind.ne.jp", 110)],
    "mail.wind.ne.jp":       [_pop("mail.wind.ne.jp", 110)],
    "po.gunmanet.ne.jp":     [_pop("po.wind.ne.jp",   110)],
    "po.gunmanet.or.jp":     [_pop("po.wind.ne.jp",   110)],
    "po.wind.co.jp":         [_pop("po.wind.ne.jp",   110)],
    "po.wind.jp":            [_pop("po.wind.ne.jp",   110)],
    "po.wind.ne.jp":         [_pop("po.wind.ne.jp",   110)],
    "so.wind.jp":            [_imap("so.wind.ne.jp",  143)],
    "so.wind.ne.jp":         [_imap("so.wind.ne.jp",  143)],

    # Other Japanese
    "biglobe.ne.jp":   [_pop("mail.biglobe.ne.jp",   110)],
    "goo.jp":          [_pop("pop.mail.goo.ne.jp",   110)],
    "nifty.com":       [_pop("pop.nifty.com",        110)],
    "ocn.ne.jp":       [_pop("pop.ocn.ne.jp",        995)],
    "ocn.ad.jp":       [_pop("pop.ocn.ne.jp",        995)],
    "bb-niigata.jp":   [_pop("pop.bb-niigata.jp",    110)],
    "cc9.ne.jp":       [_pop("pop.cc9.ne.jp",        110)],
    "cek.ne.jp":       [_pop("mail.cek.ne.jp",       110)],
    "clio.ne.jp":      [_pop("mail.clio.ne.jp",      110)],
    "cty-net.ne.jp":   [_pop("pops.cty-net.ne.jp",   995)],
    "cty-net.com":     [_pop("pops.cty-net.ne.jp",   995)],
    "m3.cty-net.ne.jp":[_pop("pops.cty-net.ne.jp",   995)],
    "m6.cty-net.ne.jp":[_pop("pops.cty-net.ne.jp",   995)],
    "e23.jp":          [_pop("mbox.iijmio-mail.jp",  110)],
    "iijmio-mail.jp":  [_pop("mbox.iijmio-mail.jp",  110)],
    "miobox.jp":       [_pop("mbox.iijmio-mail.jp",  110)],
    "miomio.jp":       [_pop("mbox.iijmio-mail.jp",  110)],
    "x-il.jp":         [_pop("mbox.iijmio-mail.jp",  110)],
    "hal.ne.jp":       [_pop("mail.hal.ne.jp",        110)],
    "hana.or.jp":      [_pop("mail.hana.or.jp",       110)],
    "iiyama-catv.ne.jp":[_pop("mail.iiyama-catv.ne.jp",110)],
    "iwafune.ne.jp":   [_pop("po.iwafune.ne.jp",      110)],
    "mail.iwafune.ne.jp":[_pop("mail.iwafune.ne.jp",  110)],
    "jet.ne.jp":       [_pop("pop.jet.ne.jp",         110)],
    "ji.jet.ne.jp":    [_pop("pop02.jet.ne.jp",       110)],
    "kelcom.net":      [_pop("pop1.kelcom.net",        110)],
    "mahoroba.ne.jp":  [_pop("mail.mahoroba.ne.jp",   110)],
    "ml.murakami.ne.jp":[_pop("ml.murakami.ne.jp",    110)],
    "mopera.net":      [_imap("mail.mopera.net",      993)],
    "nsat.jp":         [_pop("mail.nsat.jp",           110)],
    "parabox.or.jp":   [_pop("pop3.parabox.or.jp",    110)],
    "sakunet.ne.jp":   [_pop("mail.sakunet.ne.jp",    110)],
    "vp.tiki.ne.jp":   [_pop("vp.tiki.ne.jp",         110)],
    "vm.aikis.or.jp":  [_pop("mail.aikis.or.jp",      995)],
    "ybb.ne.jp":       [_pop("ybbpop.mail.yahoo.co.jp",995)],

    # ══════════════════════════════════════════════════════════════════════════
    # SOUTH KOREAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "hanmail.net": [_imap("imap.hanmail.net", 993)],
    "daum.net":    [_imap("imap.daum.net",    993)],

    # ══════════════════════════════════════════════════════════════════════════
    # AUSTRALIAN / NZ PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "bigpond.com":      [_pop("mail.bigpond.com",      995)],
    "bigpond.net.au":   [_pop("mail.bigpond.com",      995)],
    "bigpond.net":      [_pop("mail.bigpond.com",      995)],
    "telstra.com":      [_pop("mail.bigpond.com",      995)],
    "optusnet.com.au":  [_imap("imap.optusnet.com.au", 993)],
    "tpg.com.au":       [_imap("imap.tpg.com.au",      993)],
    "iinet.net.au":     [_imap("imap.iinet.net.au",    993)],
    "internode.on.net": [_imap("imap.internode.on.net",993)],
    "mbox.com.au":      [_imap("imap.mbox.com.au",     993)],
    "edumail.vic.gov.au":[_imap("imap.edumail.vic.gov.au",993)],
    "slingshot.co.nz":  [_imap("imap.slingshot.co.nz", 993)],
    "vodafone.co.nz":   [_imap("imap.vodafone.co.nz",  993)],
    "xtra.co.nz":       [_pop("pop3.xtra.co.nz",       995)],
    "ihug.co.nz":       [_imap("imap.ihug.co.nz",      993)],

    # ══════════════════════════════════════════════════════════════════════════
    # SOUTH AFRICAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "vodamail.co.za":   [_imap("imap.vodamail.co.za",  993)],
    "mweb.co.za":       [_imap("imap.mweb.co.za",      993)],
    "telkomsa.net":     [_imap("imap.telkomsa.net",     993)],
    "absamail.co.za":   [_imap("imap.absamail.co.za",  993)],
    "woodlandsnet.co.za":[_imap("imap.woodlandsnet.co.za",993)],

    # ══════════════════════════════════════════════════════════════════════════
    # BRAZILIAN PROVIDERS
    # ══════════════════════════════════════════════════════════════════════════
    "uol.com.br":   [_pop("pop3.uol.com.br",   995)],
    "terra.com.br": [_imap("imap.terra.com.br",993)],
    "bol.com.br":   [_imap("imap.bol.com.br",  993)],
    "ig.com.br":    [_imap("imap.ig.com.br",   993)],
    "globo.com":    [_imap("imap.globo.com",   993)],
    "r7.com":       [_imap("imap.r7.com",      993)],
    "gol.com":      [_imap("imap.gol.com",     993)],
    "bioclubfitness.com.br":[_imap("imap.bioclubfitness.com.br",993)],
    "dhinfo.com.br":       [_imap("imap.dhinfo.com.br",        993)],
    "escolaconcretta.com.br":[_imap("imap.escolaconcretta.com.br",993)],
    "interfact.com.br":    [_imap("imap.interfact.com.br",     993)],
    "petmaisvida.com.br":  [_imap("imap.petmaisvida.com.br",   993)],

    # ══════════════════════════════════════════════════════════════════════════
    # INDIAN / MIDDLE EAST
    # ══════════════════════════════════════════════════════════════════════════
    "rediffmail.com": [_imap("imap.rediffmail.com", 993)],
    "eim.ae":         [_imap("imap.eim.ae",          993)],

    # ══════════════════════════════════════════════════════════════════════════
    # IRISH
    # ══════════════════════════════════════════════════════════════════════════
    "iol.ie": [_imap("imap.iol.ie", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # HUNGARIAN
    # ══════════════════════════════════════════════════════════════════════════
    "freemail.hu": [_imap("imap.freemail.hu", 993)],
    "invitel.hu":  [_imap("imap.invitel.hu",  993)],

    # ══════════════════════════════════════════════════════════════════════════
    # GREEK
    # ══════════════════════════════════════════════════════════════════════════
    "freemail.gr": [_imap("imap.freemail.gr", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # LATVIAN / LITHUANIAN
    # ══════════════════════════════════════════════════════════════════════════
    "inbox.lt": [_pop("mail.inbox.lt", 995)],
    "inbox.lv": [_pop("mail.inbox.lv", 995)],

    # ══════════════════════════════════════════════════════════════════════════
    # BULGARIAN
    # ══════════════════════════════════════════════════════════════════════════
    "mail.bg": [_imap("imap.mail.bg", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # PERUVIAN
    # ══════════════════════════════════════════════════════════════════════════
    "speedy.com.pe": [_imap("imap.speedy.com.pe", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # MISC / INDEPENDENT EMAIL SERVICES
    # ══════════════════════════════════════════════════════════════════════════
    "zoho.com":      [_imap("imap.zoho.com",      993, 1), _pop("pop.zoho.com",  995, 2)],
    "zohomail.com":  [_imap("imap.zoho.com",      993)],
    "fastmail.com":  [_imap("imap.fastmail.com",  993, 1), _pop("pop.fastmail.com", 995, 2)],
    "fastmail.fm":   [_imap("imap.fastmail.com",  993)],
    "pobox.com":     [_imap("mail.pobox.com",     993)],
    "hushmail.com":  [_imap("imap.hushmail.com",  993)],
    "runbox.com":    [_imap("mail.runbox.com",    993)],
    "mailfence.com": [_imap("imap.mailfence.com", 993)],
    "startmail.com": [_imap("imap.startmail.com", 993)],
    "disroot.org":   [_imap("disroot.org",        993)],
    "riseup.net":    [_imap("mail.riseup.net",    993)],
    "inbox.com":     [_imap("imap.inbox.com",     993)],
    "lycos.com":     [_imap("imap.lycos.com",     993)],
    "lycos":         [_imap("imap.lycos.com",     993)],
    "directbox.com": [_imap("imap.directbox.com", 993)],
    "one.com":       [_imap("imap.one.com",       993)],
    "gandi.net":     [_imap("mail.gandi.net",     993)],
    "ovh.net":       [_imap("ssl0.ovh.net",       993)],
    "titan.email":   [_imap("imap.titan.email",   993)],
    "posteo.de":     [_imap("posteo.de",          143)],
    "posteo.at":     [_imap("posteo.de",          143)],
    "posteo.ch":     [_imap("posteo.de",          143)],
    "posteo.eu":     [_imap("posteo.de",          143)],
    "posteo.org":    [_imap("posteo.de",          143)],

    # ProtonMail — requires Bridge
    "protonmail.com": [_imap("mail.protonmail.ch", 993)],
    "protonmail.ch":  [_imap("mail.protonmail.ch", 993)],
    "pm.me":          [_imap("mail.protonmail.ch", 993)],
    "proton.me":      [_imap("mail.protonmail.ch", 993)],

    # Tutanota
    "tutanota.com":  [_imap("mail.tutanota.com", 993)],
    "tutamail.com":  [_imap("mail.tutanota.com", 993)],
    "tuta.io":       [_imap("mail.tutanota.com", 993)],
    "keemail.me":    [_imap("mail.tutanota.com", 993)],

    # GoDaddy
    "godaddy.com":      [_imap("imap.secureserver.net", 993, 1), _pop("pop.secureserver.net", 995, 2)],
    "privateemail.com": [_imap("mail.privateemail.com", 993)],

    # ══════════════════════════════════════════════════════════════════════════
    # MISCELLANEOUS SMALL/CUSTOM DOMAINS (from extended list)
    # ══════════════════════════════════════════════════════════════════════════
    "cgl.ucsf.edu":     [_imap("plato.cgl.ucsf.edu",   993)],
    "berlin.de":        [_pop("pop3.berlin.de",         993)],
    "hamburg.de":       [_imap("mail2.hamburg.de",      993)],
    "amethyst.broba.cc":[_pop("mail.broba.cc",          110)],
    "coral.broba.cc":   [_pop("mail.broba.cc",          110)],
    "diamond.broba.cc": [_pop("mail.broba.cc",          110)],
    "garnet.broba.cc":  [_pop("mail.broba.cc",          110)],

    # ══════════════════════════════════════════════════════════════════════════
    # CUSTOM / BUSINESS DOMAINS (from extended list)
    # ══════════════════════════════════════════════════════════════════════════
    "3devents.pro":     [_imap("imap.3devents.pro",     993)],
    "3615.info":        [_imap("imap.3615.info",        993)],
    "aedu.com":         [_imap("imap.aedu.com",         993)],
    "coffeemachineeu.com":[_imap("imap.coffeemachineeu.com",993)],
    "davidbowie.com":   [_imap("imap.davidbowie.com",   993)],
    "ekbinnovations.com":[_imap("imap.ekbinnovations.com",993)],
    "escorrtllc.com":   [_imap("imap.escorrtllc.com",   993)],
    "evercell.com":     [_imap("imap.evercell.com",     993)],
    "fabiobadalamenti.com":[_imap("imap.fabiobadalamenti.com",993)],
    "freyslandscape.com":[_imap("imap.freyslandscape.com",993)],
    "funnydanny.com":   [_imap("imap.funnydanny.com",   993)],
    "godsrollingthunder.org":[_imap("imap.godsrollingthunder.org",993)],
    "goingpublic.co":   [_imap("imap.goingpublic.co",   993)],
    "gtepsa.com":       [_imap("imap.gtepsa.com",       993)],
    "interheads.com":   [_imap("imap.interheads.com",   993)],
    "invep.net":        [_imap("imap.invep.net",        993)],
    "jamestamp.com":    [_imap("imap.jamestamp.com",    993)],
    "jonesfarms.us":    [_imap("imap.jonesfarms.us",    993)],
    "lacefieldmusic.com":[_imap("imap.lacefieldmusic.com",993)],
    "lowmansazfh.com":  [_imap("imap.lowmansazfh.com",  993)],
    "meadefirst.com":   [_imap("imap.meadefirst.com",   993)],
    "nailpouch.com":    [_imap("imap.nailpouch.com",    993)],
    "neidert.me":       [_imap("imap.neidert.me",       993)],
    "optires.com":      [_imap("imap.optires.com",      993)],
    "rachaelspianoschool.com":[_imap("imap.rachaelspianoschool.com",993)],
    "searbc.com":       [_imap("imap.searbc.com",       993)],
    "shipshapehouston.com":[_imap("imap.shipshapehouston.com",993)],
    "spenfam.com":      [_imap("imap.spenfam.com",      993)],
    "synapseengineering.com":[_imap("imap.synapseengineering.com",993)],
    "techtrade.us":     [_imap("imap.techtrade.us",     993)],
    "teliszewski.com":  [_imap("imap.teliszewski.com",  993)],
    "thefitdesk.com":   [_imap("imap.thefitdesk.com",   993)],
    "thelovetts.us":    [_imap("imap.thelovetts.us",    993)],
    "tntmediallc.com":  [_imap("imap.tntmediallc.com",  993)],
    "toyrecords.com":   [_imap("imap.toyrecords.com",   993)],
    "vandermorganrealty.com":[_imap("imap.vandermorganrealty.com",993)],
    "vjmmedia.com":     [_imap("imap.vjmmedia.com",     993)],
    "wavepointmail.com":[_imap("imap.wavepointmail.com",993)],
    "webtennis.net":    [_imap("imap.webtennis.net",    993)],
    "zoom-a.com":       [_imap("imap.zoom-a.com",       993)],
    "vagroskydesign.com":[_imap("imap.vagroskydesign.com",993)],
    "vaginalrat.de":    [_imap("imap.vaginalrat.de",    993)],

    # ══════════════════════════════════════════════════════════════════════════
    # INDONESIAN / OTHER ASIAN
    # ══════════════════════════════════════════════════════════════════════════
    "telegram.org":   [],   # No IMAP
}

# ─────────────────────────────────────────────────────────────────────────────
# Entries recovered from a corrupted append (previously lost inside get_stats)
# ─────────────────────────────────────────────────────────────────────────────
PROVIDER_DATABASE.update({
        "mail.tmwlsw.com": [ServerConfig("imap.mail.tmwlsw.com", 143, Protocol.IMAP, 1)],
    "gamerspace.online": [ServerConfig("imap.gamerspace.online", 143, Protocol.IMAP, 1)],
    "telefonica.net": [_imap("imap.telefonica.net", 993)],
    "montevideo.com.uy": [ServerConfig("mail.montevideo.com.uy", 143, Protocol.IMAP, 1)],
    "topnet.tn": [ServerConfig("imap.topnet.tn", 143, Protocol.IMAP, 1)],
    "lausitz.la": [_imap("imap.lausitz.la", 993)],
    "tvnetwork.hu": [_imap("imap.tvnetwork.hu", 993)],
    "sw278.com": [ServerConfig("mail.sw278.com", 143, Protocol.IMAP, 1)],
    "singnet.com.sg": [_imap("imap.singnet.com.sg", 993)],
    "mingxuan8.com": [ServerConfig("mail.mingxuan8.com", 143, Protocol.IMAP, 1)],
    "webstorm.co.za": [ServerConfig("imap.webstorm.co.za", 143, Protocol.IMAP, 1)],
    "alumnos.uvigo.es": [_imap("imap.alumnos.uvigo.es", 993)],
    "u2.com": [_imap("imap.u2.com", 993)],
    "chmail.ir": [_imap("imap.chmail.ir", 993)],
    "luoyue.cc": [_imap("imap.luoyue.cc", 993)],
    "vip.hr": [_imap("mail.vip.hr", 993)],
    "gmr.gmerspace.online": [ServerConfig("imap.gmr.gmerspace.online", 143, Protocol.IMAP, 1)],
    "ethereal.email": [_imap("imap.ethereal.email", 993)],
    "netvision.net.il": [ServerConfig("mail.netvision.net.il", 143, Protocol.IMAP, 1)],
    "1.humail.club": [_imap("imap.1.humail.club", 993)],
    "convictionjo.ru": [_imap("mail.convictionjo.ru", 993)],
    "interfree.it": [ServerConfig("imap.interfree.it", 143, Protocol.IMAP, 1)],
    "cheapnet.it": [_imap("imap.cheapnet.it", 993)],
    "uralweb.ru": [_imap("mail.uralweb.ru", 993)],
    "movistar.es": [_imap("imap.movistar.es", 993)],
    "wugeyi.cn": [_imap("mail.wugeyi.cn", 993)],
    "ldsubmissions.com": [_imap("mail.ldsubmissions.com", 993)],
    "euromail.hu": [ServerConfig("imap.euromail.hu", 143, Protocol.IMAP, 1)],
    "sopranojo.ru": [_imap("mail.sopranojo.ru", 993)],
    "mksm88.com": [ServerConfig("imap.mksm88.com", 143, Protocol.IMAP, 1)],
    "dream.jp": [ServerConfig("imap.dream.jp", 143, Protocol.IMAP, 1)],
    "sion.com": [_imap("imap.sion.com", 993)],
    "dtccmail.com": [_imap("imap.dtccmail.com", 993)],
    "wmhotmail.com": [_imap("imap.wmhotmail.com", 993)],
    "west-telecom.com": [ServerConfig("imap.west-telecom.com", 143, Protocol.IMAP, 1)],
    "sch.gr": [_imap("mail.sch.gr", 993)],
    "chinaxqm.com": [_imap("imap.chinaxqm.com", 993)],
    "copyrightjo.ru": [_imap("mail.copyrightjo.ru", 993)],
    "nordnet.fr": [ServerConfig("imap.nordnet.fr", 143, Protocol.IMAP, 1)],
    "jcom.zaq.ne.jp": [_imap("imap.jcom.zaq.ne.jp", 993)],
    "a1net.hr": [_imap("mail.a1net.hr", 993)],
    "miha33.com": [_imap("imap.miha33.com", 993)],
    "kodder.win": [_imap("mail.kodder.win", 993)],
    "atorymail.com": [_imap("mail.atorymail.com", 993)],
    "byala1.cn": [ServerConfig("mail.byala1.cn", 143, Protocol.IMAP, 1)],
    "ddgitalgame.pl": [_imap("mail.ddgitalgame.pl", 993)],
    "emba.com.ar": [_imap("imap.emba.com.ar", 993)],
    "tp.edu.tw": [ServerConfig("imap.tp.edu.tw", 143, Protocol.IMAP, 1)],
    "springjo.ru": [_imap("mail.springjo.ru", 993)],
    "tmwlsw.com": [ServerConfig("imap.tmwlsw.com", 143, Protocol.IMAP, 1)],
    "icn.od.ua": [_imap("imap.icn.od.ua", 993)],
    "384.jp": [_imap("mail.384.jp", 993)],
    "mclink.it": [_imap("imap.mclink.it", 993)],
    "infonegocio.com": [_imap("imap.infonegocio.com", 993)],
    "ys5738.cn": [_imap("mail.ys5738.cn", 993)],
    "hostprofis.at": [_imap("imap.hostprofis.at", 993)],
    "tek-up.tn": [_imap("imap.tek-up.tn", 993)],
    "hi.enjoy.ne.jp": [_imap("mail.hi.enjoy.ne.jp", 993)],
    "fastemailsystems.com": [ServerConfig("mail.fastemailsystems.com", 143, Protocol.IMAP, 1)],
    "junzaigames.icu": [_imap("imap.junzaigames.icu", 993)],
    "contradictionjo.ru": [_imap("mail.contradictionjo.ru", 993)],
    "gm.gmrspace.site": [ServerConfig("imap.gm.gmrspace.site", 143, Protocol.IMAP, 1)],
    "imailit.com": [_imap("imap.imailit.com", 993)],
    "kuaihaosheng000.com": [ServerConfig("mail.kuaihaosheng000.com", 143, Protocol.IMAP, 1)],
    "ajsn.co.ke": [_imap("mail.ajsn.co.ke", 993)],
    "morrisbb.net": [_imap("mail.morrisbb.net", 993)],
    "iprimus.com.au": [ServerConfig("imap.iprimus.com.au", 143, Protocol.IMAP, 1)],
    "loksi.win": [_imap("mail.loksi.win", 993)],
    "hi2.enjoy.ne.jp": [_imap("mail.hi2.enjoy.ne.jp", 993)],
    "gazhkj.com": [ServerConfig("imap.gazhkj.com", 143, Protocol.IMAP, 1)],
    "uuemail.cn": [_imap("imap.uuemail.cn", 993)],
    "asypra.com": [_imap("mail.asypra.com", 993)],
    "raymanmail.com": [_imap("mail.raymanmail.com", 993)],
    "gnet.tn": [ServerConfig("imap.gnet.tn", 143, Protocol.IMAP, 1)],
    "dcsi.net.au": [_imap("imap.dcsi.net.au", 993)],
    "dfirstmail.com": [_imap("mail.dfirstmail.com", 993)],
    "ufamts.ru": [_imap("mail.ufamts.ru", 993)],
    "521mail.cn": [ServerConfig("imap.521mail.cn", 143, Protocol.IMAP, 1)],
    "yahoooe.com": [_imap("imap.yahoooe.com", 993)],
    "onionmail.org": [_imap("imap.onionmail.org", 993)],
    "aaliyun.cc": [_imap("mail.aaliyun.cc", 993)],
    "wibox.fr": [_imap("imap.wibox.fr", 993)],
    "submite.win": [_imap("mail.submite.win", 993)],
    "justbeflex.biz": [_imap("imap.justbeflex.biz", 993)],
    "supanet.com": [ServerConfig("imap.supanet.com", 143, Protocol.IMAP, 1)],
    "kingking2024.com": [ServerConfig("imap.kingking2024.com", 143, Protocol.IMAP, 1)],
    "telesourcia.com": [_imap("imap.telesourcia.com", 993)],
    "mars.dti.ne.jp": [ServerConfig("imap.mars.dti.ne.jp", 143, Protocol.IMAP, 1)],
    "ozone.net": [ServerConfig("imap.ozone.net", 143, Protocol.IMAP, 1)],
    "lydw.club": [ServerConfig("imap.lydw.club", 143, Protocol.IMAP, 1)],
    "bolivianomail.com": [_imap("mail.bolivianomail.com", 993)],
    "steliosh.net": [_imap("mail.steliosh.net", 993)],
    "aut.ac.ir": [_imap("imap.aut.ac.ir", 993)],
    "chromomail.com": [_imap("mail.chromomail.com", 993)],
    "loveworld360.com": [ServerConfig("imap.loveworld360.com", 143, Protocol.IMAP, 1)],
    "steamnn.com": [ServerConfig("imap.steamnn.com", 143, Protocol.IMAP, 1)],
    "britishschool.eu": [_imap("imap.britishschool.eu", 993)],
    "newton.nir.jp": [_imap("mail.newton.nir.jp", 993)],
    "xfdw163.com": [ServerConfig("mail.xfdw163.com", 143, Protocol.IMAP, 1)],
    "aforisma.org": [_imap("imap.aforisma.org", 993)],
    "dmobile-etc.fr": [_imap("imap.dmobile-etc.fr", 993)],
    "steamgame007.com": [_imap("mail.steamgame007.com", 993)],
    "gndec.ac.in": [_imap("mail.gndec.ac.in", 993)],
    "tearyeye.win": [_imap("mail.tearyeye.win", 993)],
    "fmailnex.com": [_imap("mail.fmailnex.com", 993)],
    "2925.com": [ServerConfig("imap.2925.com", 143, Protocol.IMAP, 1)],
    "singnet.com": [_imap("imap.singnet.com", 993)],
    "itum.mrt.ac.lk": [ServerConfig("mail.itum.mrt.ac.lk", 143, Protocol.IMAP, 1)],
    "aceomail.com": [_imap("mail.aceomail.com", 993)],
    "jegger.win": [_imap("mail.jegger.win", 993)],
    "mx1.ttcn.ne.jp": [ServerConfig("imap.mx1.ttcn.ne.jp", 143, Protocol.IMAP, 1)],
    "139.tw": [_imap("imap.139.tw", 993)],
    "stagiaire-humanbooster.com": [_imap("imap.stagiaire-humanbooster.com", 993)],
    "firstmailler.net": [_imap("mail.firstmailler.net", 993)],
    "bfirstmail.com": [_imap("mail.bfirstmail.com", 993)],
    "zonnet.nl": [_imap("imap.zonnet.nl", 993)],
    "eurus.dti.ne.jp": [ServerConfig("imap.eurus.dti.ne.jp", 143, Protocol.IMAP, 1)],
    "aurora.dti.ne.jp": [ServerConfig("imap.aurora.dti.ne.jp", 143, Protocol.IMAP, 1)],
    "people.net.au": [_imap("imap.people.net.au", 993)],
    "instantmail.co.in": [_imap("mail.instantmail.co.in", 993)],
    "modares.ac.ir": [_imap("mail.modares.ac.ir", 993)],
    "degters.win": [_imap("mail.degters.win", 993)],
    "tcn-catv.ne.jp": [_imap("imap.tcn-catv.ne.jp", 993)],
    "hi3.enjoy.ne.jp": [_imap("mail.hi3.enjoy.ne.jp", 993)],
    "nvc.net": [ServerConfig("imap.nvc.net", 143, Protocol.IMAP, 1)],
    "aloha.net": [_imap("mail.aloha.net", 993)],
    "iris.dti.ne.jp": [ServerConfig("imap.iris.dti.ne.jp", 143, Protocol.IMAP, 1)],
    "tmwy2.site": [ServerConfig("imap.tmwy2.site", 143, Protocol.IMAP, 1)],
    "ou5.site": [ServerConfig("imap.ou5.site", 143, Protocol.IMAP, 1)],
    "mail.az": [ServerConfig("imap.mail.az", 143, Protocol.IMAP, 1)],
    "sfirstmail.com": [_imap("mail.sfirstmail.com", 993)],
    "mineo.jp": [ServerConfig("imap.mineo.jp", 143, Protocol.IMAP, 1)],
    "maxdrib.com": [_imap("mail.maxdrib.com", 993)],
    "sanly.tm": [_imap("imap.sanly.tm", 993)],
    "mail.zp.ua": [ServerConfig("mail.mail.zp.ua", 143, Protocol.IMAP, 1)],
    "mx3.ttcn.ne.jp": [ServerConfig("imap.mx3.ttcn.ne.jp", 143, Protocol.IMAP, 1)],
    "forthnet.gr": [_imap("mail.forthnet.gr", 993)],
    "wbcs.nir.jp": [_imap("mail.wbcs.nir.jp", 993)],
    "fmaild.com": [_imap("mail.fmaild.com", 993)],
    "splius.lt": [_imap("imap.splius.lt", 993)],
    "batam.go.id": [_imap("mail.batam.go.id", 993)],
    "ts-r.tepm.jp": [_imap("mail.ts-r.tepm.jp", 993)],
    "csmena.com": [_imap("imap.csmena.com", 993)],
    "fides.dti.ne.jp": [ServerConfig("imap.fides.dti.ne.jp", 143, Protocol.IMAP, 1)],
    "013net.net": [ServerConfig("mail.013net.net", 143, Protocol.IMAP, 1)],
    "mideon.nir.jp": [_imap("mail.mideon.nir.jp", 993)],
    "innbox.lv": [ServerConfig("imap.innbox.lv", 143, Protocol.IMAP, 1)],
    "paragoninnovation.net": [_imap("imap.paragoninnovation.net", 993)],
    "dunia.sy": [ServerConfig("mail.dunia.sy", 143, Protocol.IMAP, 1)],
    "wildbmail.com": [_imap("mail.wildbmail.com", 993)],
    "mcnoodles.top": [ServerConfig("imap.mcnoodles.top", 143, Protocol.IMAP, 1)],
    "mx7.ttcn.ne.jp": [ServerConfig("imap.mx7.ttcn.ne.jp", 143, Protocol.IMAP, 1)],
    "remus.dti.ne.jp": [ServerConfig("imap.remus.dti.ne.jp", 143, Protocol.IMAP, 1)],
})


# ─────────────────────────────────────────────────────────────────────────────
# Public helpers
# ─────────────────────────────────────────────────────────────────────────────

def get_servers_for_domain(domain: str) -> list[ServerConfig]:
    """Return server list for domain (empty list if unknown)."""
    return PROVIDER_DATABASE.get(domain.lower().strip(), [])


def is_known_domain(domain: str) -> bool:
    """Check whether the domain is in the provider database."""
    return domain.lower().strip() in PROVIDER_DATABASE


def get_all_known_domains() -> list[str]:
    """Return sorted list of all known domains."""
    return sorted(PROVIDER_DATABASE.keys())


def get_stats() -> dict:
    """Return database statistics."""
    total_servers = sum(len(v) for v in PROVIDER_DATABASE.values())
    imap_ssl = sum(
        1 for servers in PROVIDER_DATABASE.values()
        for s in servers if s.protocol == Protocol.IMAP_SSL
    )
    pop3_ssl = sum(
        1 for servers in PROVIDER_DATABASE.values()
        for s in servers if s.protocol == Protocol.POP3_SSL
    )
    imap_plain = sum(
        1 for servers in PROVIDER_DATABASE.values()
        for s in servers if s.protocol == Protocol.IMAP
    )
    pop3_plain = sum(
        1 for servers in PROVIDER_DATABASE.values()
        for s in servers if s.protocol == Protocol.POP3
    )
    return {
        "domains":    len(PROVIDER_DATABASE),
        "servers":    total_servers,
        "imap_ssl":   imap_ssl,
        "pop3_ssl":   pop3_ssl,
        "imap_plain": imap_plain,
        "pop3_plain": pop3_plain,
    }


# ═════════════════════════════════════════════════════════════════════════════
# V4 EXPANSION — additional verified provider domains
# ═════════════════════════════════════════════════════════════════════════════

# Reusable server groups (shared by many regional domains) ────────────────────
_GMAIL = [
    _imap("imap.gmail.com", 993, 1),
    _imap("imap.googlemail.com", 993, 2),
    _pop("pop.gmail.com", 995, 3),
]
_OUTLOOK = [
    _imap("imap-mail.outlook.com", 993, 1),
    _imap("outlook.office365.com", 993, 2),
    _pop("outlook.office365.com", 995, 3),
]
_YAHOO = [
    _imap("imap.mail.yahoo.com", 993, 1),
    _pop("pop.mail.yahoo.com", 995, 2),
]
_AOL = [
    _imap("imap.aol.com", 993, 1),
    _pop("pop.aol.com", 995, 2),
]
_GMX = [
    _imap("imap.gmx.net", 993, 1),
    _imap("imap.gmx.com", 993, 2),
    _pop("pop.gmx.net", 995, 3),
    _pop("pop3.gmx.net", 995, 4),
]
_MAILCOM = [
    _imap("imap.mail.com", 993, 1),
    _imap("imap.gmx.net", 993, 2),
    _pop("pop.mail.com", 995, 3),
    _pop("pop.gmx.net", 995, 4),
]
_YANDEX = [
    _imap("imap.yandex.com", 993, 1),
    _imap("imap.yandex.ru", 993, 2),
    _pop("pop.yandex.com", 995, 3),
]
_MAILRU = [
    _imap("imap.mail.ru", 993, 1),
    _pop("pop.mail.ru", 995, 2),
]
_QQ = [
    _imap("imap.qq.com", 993, 1),
    _pop("pop.qq.com", 995, 2),
]
_ZOHO_GENERIC = [
    _imap("imap.zoho.com", 993, 1),
    _pop("pop.zoho.com", 995, 2),
]
_APPLE = [_imap("imap.mail.me.com", 993, 1)]
_NO_IMAP: list = []          # providers that genuinely have no IMAP/POP3 access

PROVIDER_DATABASE.update({
    # ── Microsoft consumer (regional) ────────────────────────────────────────
    **{d: _OUTLOOK for d in (
        "hotmail.pt", "hotmail.gr", "hotmail.be", "hotmail.dk", "hotmail.fi",
        "hotmail.hu", "hotmail.ie", "hotmail.in", "hotmail.my", "hotmail.no",
        "hotmail.pl", "hotmail.se", "hotmail.sg", "hotmail.tr", "hotmail.ar",
        "hotmail.cl", "hotmail.co", "hotmail.il", "hotmail.mx", "hotmail.com.mx",
        "hotmail.com.co", "hotmail.com.ar", "hotmail.com.pe", "hotmail.com.tr",
        "hotmail.com.tw", "hotmail.co.th", "hotmail.co.kr", "hotmail.com.hk",
        "hotmail.com.sg", "hotmail.com.br", "hotmail.co.id",
        "live.com.my", "live.com.ph", "live.co.za", "live.com.mx",
        "live.com.sg", "live.co.th", "live.com.tr", "live.com.ua",
        "live.com.ar", "live.com.br", "live.co.in", "live.com.hk",
        "msn.com.tr", "msn.com.cn",
    )},
    # ── Yahoo (regional) ─────────────────────────────────────────────────────
    **{d: _YAHOO for d in (
        "yahoo.co.in", "yahoo.co.kr", "yahoo.co.th", "yahoo.com.hk",
        "yahoo.com.my", "yahoo.com.ph", "yahoo.com.sg", "yahoo.com.tr",
        "yahoo.com.tw", "yahoo.com.ua", "yahoo.com.cn", "yahoo.co.id",
        "yahoo.dk", "yahoo.fi", "yahoo.hu", "yahoo.ie", "yahoo.nl",
        "yahoo.pl", "yahoo.pt", "yahoo.sg", "yahoo.at", "yahoo.be",
        "yahoo.in", "yahoo.co.za", "yahoo.com.vn",
    )},
    # ── AOL / AIM (regional) ─────────────────────────────────────────────────
    **{d: _AOL for d in (
        "aol.co.uk", "aol.fr", "aol.it", "aol.es", "aol.com.br",
        "aol.com.mx", "aol.co.jp", "aim.co.uk",
    )},
    # ── GMX / Mail.com family ────────────────────────────────────────────────
    **{d: _GMX for d in (
        "gmx.net", "gmx.com", "gmx.de", "gmx.at", "gmx.ch", "gmx.us",
        "gmx.co.uk", "gmx.fr", "gmx.ru", "gmx.cc", "gmx.co.jp",
    )},
    **{d: _MAILCOM for d in (
        "mail.com", "email.com", "post.com", "inbox.com", "usa.com",
        "canada.com", "china.com", "europe.com", "freemail.de",
        "onlinehome.de", "onlinehome.eu", "internet.com", "mail.ru.com",
    )},
    # ── German providers ─────────────────────────────────────────────────────
    "web.de":      [_pop("pop3.web.de", 995, 1), _imap("imap.web.de", 993, 2)],
    "t-online.de": [_imap("imap.t-online.de", 993, 1), _pop("pop.t-online.de", 995, 2)],
    "freenet.de":  [_pop("pop.freenet.de", 995, 1), _imap("imap.freenet.de", 993, 2)],
    "mailbox.org": [_imap("imap.mailbox.org", 993, 1), _pop("pop.mailbox.org", 995, 2)],
    "posteo.de":   [_imap("imap.posteo.de", 993, 1), _pop("pop.posteo.de", 995, 2)],
    "arcor.de":    [_pop("pop3.arcor.de", 995, 1), _imap("imap.arcor.de", 993, 2)],
    # ── IONOS / 1&1 ──────────────────────────────────────────────────────────
    **{d: [_imap("imap.ionos.com", 993, 1), _imap("imap.ionos.de", 993, 2),
            _pop("pop.ionos.com", 995, 3), _pop("pop.ionos.de", 995, 4)]
       for d in ("ionos.com", "ionos.de", "ionos.co.uk", "ionos.fr",
                 "ionos.es", "ionos.it", "1und1.de", "1und1.net")},
    # ── French providers ─────────────────────────────────────────────────────
    "free.fr":     [_imap("imap.free.fr", 993, 1), _pop("pop.free.fr", 995, 2)],
    "laposte.net": [_imap("imap.laposte.net", 993, 1), _pop("pop.laposte.net", 995, 2)],
    "orange.fr":   [_imap("imap.orange.fr", 993, 1), _pop("pop.orange.fr", 995, 2)],
    "sfr.fr":      [_imap("imap.sfr.fr", 993, 1), _pop("pop.sfr.fr", 995, 2)],
    "numericable.fr": [_imap("imap.numericable.fr", 993, 1), _pop("pop.numericable.fr", 995, 2)],
    # ── Dutch / Belgian ──────────────────────────────────────────────────────
    "ziggo.nl":   [_imap("imap.ziggo.nl", 993, 1), _pop("pop.ziggo.nl", 995, 2)],
    "xs4all.nl":  [_imap("imap.xs4all.nl", 993, 1), _pop("pop.xs4all.nl", 995, 2)],
    "home.nl":    [_imap("imap.home.nl", 993, 1), _pop("pop.home.nl", 995, 2)],
    "telenet.be": [_imap("imap.telenet.be", 993, 1), _pop("pop.telenet.be", 995, 2)],
    "bpost.be":   [_imap("imap.bpost.be", 993, 1), _pop("pop.bpost.be", 995, 2)],
    # ── Italian ──────────────────────────────────────────────────────────────
    "virgilio.it": [_pop("pop.virgilio.it", 995, 1), _imap("imap.virgilio.it", 993, 2)],
    "alice.it":    [_pop("pop.alice.it", 995, 1), _imap("imap.alice.it", 993, 2)],
    "tiscali.it":  [_pop("pop.tiscali.it", 995, 1), _imap("imap.tiscali.it", 993, 2)],
    "tin.it":      [_pop("pop.tin.it", 995, 1), _imap("imap.tin.it", 993, 2)],
    # ── Spanish / Portuguese ─────────────────────────────────────────────────
    "telefonica.net": [_pop("pop3.telefonica.net", 995, 1), _imap("imap.telefonica.net", 993, 2)],
    "movistar.es":    [_imap("imap.movistar.es", 993, 1), _pop("pop.movistar.es", 995, 2)],
    "sapo.pt":        [_imap("imap.sapo.pt", 993, 1), _pop("pop.sapo.pt", 995, 2)],
    "oninet.pt":      [_imap("imap.oninet.pt", 993, 1), _pop("pop.oninet.pt", 995, 2)],
    # ── Brazilian / Latin-American ───────────────────────────────────────────
    "uol.com.br":   [_pop("pop.uol.com.br", 995, 1), _imap("imap.uol.com.br", 993, 2)],
    "globo.com":    [_pop("pop.globo.com", 995, 1), _imap("imap.globo.com", 993, 2)],
    "bol.com.br":   [_pop("pop.bol.com.br", 995, 1), _imap("imap.bol.com.br", 993, 2)],
    "ig.com.br":    [_pop("pop.ig.com.br", 995, 1), _imap("imap.ig.com.br", 993, 2)],
    "terra.com.br": [_pop("pop.terra.com.br", 995, 1), _imap("imap.terra.com.br", 993, 2)],
    "prodigy.net.mx": [_pop("pop.prodigy.net.mx", 995, 1), _imap("imap.prodigy.net.mx", 993, 2)],
    # ── Polish ───────────────────────────────────────────────────────────────
    "wp.pl":      [_imap("imap.wp.pl", 993, 1), _pop("pop.wp.pl", 995, 2)],
    "onet.pl":    [_imap("imap.onet.pl", 993, 1), _pop("pop.onet.pl", 995, 2)],
    "o2.pl":      [_imap("imap.o2.pl", 993, 1), _pop("pop.o2.pl", 995, 2)],
    "interia.pl": [_imap("imap.interia.pl", 993, 1), _pop("pop.interia.pl", 995, 2)],
    "wp.onet.pl": [_imap("imap.wp.pl", 993, 1), _pop("pop.wp.pl", 995, 2)],
    # ── Czech / Slovak / Hungarian / Romanian ────────────────────────────────
    "seznam.cz":  [_pop("pop3.seznam.cz", 995, 1), _imap("imap.seznam.cz", 993, 2)],
    "centrum.cz": [_imap("imap.centrum.cz", 993, 1), _pop("pop.centrum.cz", 995, 2)],
    "volny.cz":   [_imap("imap.volny.cz", 993, 1), _pop("pop.volny.cz", 995, 2)],
    "post.sk":    [_imap("imap.post.sk", 993, 1), _pop("pop.post.sk", 995, 2)],
    "freemail.hu": [_imap("imap.freemail.hu", 993, 1), _pop("pop.freemail.hu", 995, 2)],
    "mail.ru": _MAILRU, "bk.ru": _MAILRU, "inbox.ru": _MAILRU,
    "list.ru": _MAILRU, "internet.ru": _MAILRU, "mail.ua": _MAILRU,
    "mail.by": _MAILRU, "mail.kz": _MAILRU, "mail.am": _MAILRU,
    "rambler.ru": [_imap("imap.rambler.ru", 993, 1), _pop("pop.rambler.ru", 995, 2)],
    # ── Yandex (regional) ────────────────────────────────────────────────────
    **{d: _YANDEX for d in (
        "yandex.com", "yandex.ru", "yandex.ua", "yandex.kz", "yandex.by",
        "yandex.com.tr", "yandex.fr", "yandex.de", "yandex.com.eg",
        "yandex.net", "ya.ru", "yandex.ru.com",
    )},
    # ── Apple iCloud ─────────────────────────────────────────────────────────
    "icloud.com": _APPLE, "me.com": _APPLE, "mac.com": _APPLE,
    # ── Zoho (regional) ──────────────────────────────────────────────────────
    "zoho.com":    [_imap("imap.zoho.com", 993, 1), _pop("pop.zoho.com", 995, 2)],
    "zoho.eu":     [_imap("imap.zoho.eu", 993, 1), _pop("pop.zoho.eu", 995, 2)],
    "zoho.in":     [_imap("imap.zoho.in", 993, 1), _pop("pop.zoho.in", 995, 2)],
    "zoho.com.au": [_imap("imap.zoho.com.au", 993, 1), _pop("pop.zoho.com.au", 995, 2)],
    "zoho.com.cn": [_imap("imap.zoho.com.cn", 993, 1), _pop("pop.zoho.com.cn", 995, 2)],
    # ── China: Tencent / NetEase / Sina / Sohu ───────────────────────────────
    "qq.com":     _QQ, "foxmail.com": _QQ, "foxmail.cn": _QQ,
    "163.com": [_imap("imap.163.com", 993, 1), _pop("pop.163.com", 995, 2)],
    "126.com": [_imap("imap.126.com", 993, 1), _pop("pop.126.com", 995, 2)],
    "yeah.net": [_imap("imap.yeah.net", 993, 1), _pop("pop.yeah.net", 995, 2)],
    "188.com": [_imap("imap.188.com", 993, 1), _pop("pop.188.com", 995, 2)],
    "sina.com":  [_pop("pop3.sina.com", 995, 1), _imap("imap.sina.com", 993, 2)],
    "sina.cn":   [_pop("pop3.sina.com", 995, 1), _imap("imap.sina.com", 993, 2)],
    "sohu.com":  [_pop("pop3.sohu.com", 995, 1), _imap("imap.sohu.com", 993, 2)],
    "tom.com":   [_pop("pop.tom.com", 995, 1), _imap("imap.tom.com", 993, 2)],
    "21cn.com":  [_imap("imap.21cn.com", 993, 1), _pop("pop.21cn.com", 995, 2)],
    "aliyun.com": [_imap("imap.qiye.aliyun.com", 993, 1),
                   _pop("pop.qiye.aliyun.com", 995, 2)],
    # ── Korea / Japan consumer ───────────────────────────────────────────────
    "naver.com":    [_imap("imap.naver.com", 993, 1), _pop("pop.naver.com", 995, 2)],
    "daum.net":     [_imap("imap.daum.net", 993, 1), _pop("pop.daum.net", 995, 2)],
    "hanmail.net":  [_imap("imap.daum.net", 993, 1), _pop("pop.daum.net", 995, 2)],
    "nate.com":     [_imap("imap.nate.com", 993, 1), _pop("pop.nate.com", 995, 2)],
    "mail.yahoo.co.in": [_imap("imap.mail.yahoo.com", 993, 1)],
    # ── India / Middle-East / Africa ─────────────────────────────────────────
    "rediffmail.com": [_imap("imap.rediffmail.com", 993, 1),
                       _pop("pop.rediffmail.com", 995, 2)],
    "mail.ru.com": _MAILRU,
    "yandex.com.eg": _YANDEX, "yandex.com.sa": _YANDEX,
    "yandex.com.ma": _YANDEX, "yandex.com.ua": _YANDEX,
    "webmail.co.za": [_imap("imap.webmail.co.za", 993, 1),
                      _pop("pop.webmail.co.za", 995, 2)],
    # ── North-American ISPs ──────────────────────────────────────────────────
    "comcast.net":  [_imap("imap.comcast.net", 993, 1), _pop("pop3.comcast.net", 995, 2)],
    "cox.net":      [_imap("imap.cox.net", 993, 1), _pop("pop3.cox.net", 995, 2)],
    "att.net":      _YAHOO, "sbcglobal.net": _YAHOO, "bellsouth.net": _YAHOO,
    "swbell.net":   _YAHOO, "pacbell.net": _YAHOO, "nvbell.net": _YAHOO,
    "ameritech.net": _YAHOO, "prodigy.net": _YAHOO, "wmconnect.com": _YAHOO,
    "verizon.net":  _YAHOO, "juno.com": _YAHOO, "netzero.net": _YAHOO,
    "btinternet.com": _YAHOO, "btopenworld.com": _YAHOO, "bt.com": _YAHOO,
    "shaw.ca":      [_imap("imap.shaw.ca", 993, 1), _pop("pop.shaw.ca", 995, 2)],
    "telus.net":    [_imap("imap.telus.net", 993, 1), _pop("pop.telus.net", 995, 2)],
    "rogers.com":   [_imap("imap.rogers.com", 993, 1), _pop("pop.rogers.com", 995, 2)],
    # ── Fastmail / Mailbox.eu-class ──────────────────────────────────────────
    "fastmail.com": [_imap("imap.fastmail.com", 993, 1), _imap("imap.fastmail.fm", 993, 2)],
    "fastmail.fm":  [_imap("imap.fastmail.fm", 993, 1), _imap("imap.fastmail.com", 993, 2)],
    "mailfence.be": [_imap("imap.mailfence.com", 993, 1), _pop("pop.mailfence.com", 995, 2)],
    # ── Ukrainian / Israeli / Turkish freemail ───────────────────────────────
    "ukr.net":  [_imap("imap.ukr.net", 993, 1), _pop("pop.ukr.net", 995, 2)],
    "i.ua":     [_imap("imap.i.ua", 993, 1), _pop("pop.i.ua", 995, 2)],
    "walla.co.il": [_imap("imap.walla.co.il", 993, 1), _pop("pop.walla.co.il", 995, 2)],
    "zahav.net.il": [_imap("imap.zahav.net.il", 993, 1), _pop("pop.zahav.net.il", 995, 2)],
    "superonline.com": [_imap("imap.superonline.com", 993, 1),
                        _pop("pop.superonline.com", 995, 2)],
    # ── Providers with NO IMAP/POP3 access (fail fast, don't probe) ──────────
    "proton.me": _NO_IMAP, "protonmail.com": _NO_IMAP, "pm.me": _NO_IMAP,
    "protonmail.ch": _NO_IMAP, "proton.me.com": _NO_IMAP,
    "tutanota.com": _NO_IMAP, "tutanota.de": _NO_IMAP, "tuta.com": _NO_IMAP,
    "tuta.io": _NO_IMAP, "keemail.me": _NO_IMAP, "tutanota.com.br": _NO_IMAP,
    "hey.com": _NO_IMAP,
})


# ═════════════════════════════════════════════════════════════════════════════
# ALIAS RULES — regex patterns that recognise thousands of regional variants
# (e.g. every hotmail.xx / yahoo.xx / gmx.xx domain maps to its provider).
# Exact PROVIDER_DATABASE keys always take precedence over these rules.
# ═════════════════════════════════════════════════════════════════════════════

import re as _re

ALIAS_RULES: list[tuple[_re.Pattern, list]] = [
    (_re.compile(r"^(hotmail|outlook|live|msn|passport)\."), _OUTLOOK),
    (_re.compile(r"^(yahoo|ymail|rocketmail|myyahoo)\."),   _YAHOO),
    (_re.compile(r"^(aol|aim)\."),                          _AOL),
    (_re.compile(r"^gmx\."),                                _GMX),
    (_re.compile(r"^(mail|email|post|inbox|usa|canada|china|europe)\.com$"), _MAILCOM),
    (_re.compile(r"^(yandex|ya)\."),                         _YANDEX),
    (_re.compile(r"^(gmail|googlemail|google)\."),          _GMAIL),
    (_re.compile(r"^(qq|foxmail)\."),                        _QQ),
    (_re.compile(r"^(zoho)\."),                              _ZOHO_GENERIC),
    (_re.compile(r"^(icloud\.com|me\.com|mac\.com)$"),      _APPLE),
    (_re.compile(r"^(protonmail|proton|protonme)\."),       _NO_IMAP),
    (_re.compile(r"^pm\.me$"),                              _NO_IMAP),
    (_re.compile(r"^(tutanota|tuta|keemail)\."),            _NO_IMAP),
    (_re.compile(r"^(btinternet|btopenworld)\."),           _YAHOO),
    (_re.compile(r"^(att|sbcglobal|bellsouth|swbell|pacbell|nvbell|ameritech|prodigy|wmconnect)\."), _YAHOO),
    (_re.compile(r"^(bk|list|inbox|internet)\.ru$"),        _MAILRU),
    (_re.compile(r"^mail\.(ru|ua|by|kz|am)$"),              _MAILRU),
    (_re.compile(r"^(163|126|yeah|188)\.com$"), [
        _imap("imap.163.com", 993, 1), _pop("pop.163.com", 995, 2),
    ]),
]

# Domains that are known to have no IMAP/POP3 → detection must not probe them.
NO_IMAP_DOMAINS = frozenset({
    "proton.me", "protonmail.com", "pm.me", "protonmail.ch",
    "tutanota.com", "tutanota.de", "tuta.com", "tuta.io", "keemail.me",
    "telegram.org", "hey.com",
})


def _alias_servers(domain: str) -> list:
    """Return provider servers matched through the regional alias rules."""
    for pattern, servers in ALIAS_RULES:
        if pattern.match(domain):
            return servers
    return []


# Redefine the public helpers so alias matching is included everywhere.
def get_servers_for_domain(domain: str) -> list:
    """Return server list for a domain (empty list if unknown)."""
    domain = domain.lower().strip()
    servers = PROVIDER_DATABASE.get(domain)
    if servers is not None:
        return servers
    return _alias_servers(domain)


def is_known_domain(domain: str) -> bool:
    """Check whether the domain is resolvable without any network probing."""
    domain = domain.lower().strip()
    if domain in PROVIDER_DATABASE:
        return True
    return bool(_alias_servers(domain))


def has_no_imap(domain: str) -> bool:
    """True when the provider is known to expose no IMAP/POP3 at all."""
    return domain.lower().strip() in NO_IMAP_DOMAINS


def get_alias_rule_count() -> int:
    return len(ALIAS_RULES)
