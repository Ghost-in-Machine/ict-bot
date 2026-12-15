import logging,re,os
class RedactingFilter(logging.Filter):
    pat=re.compile(r"(?i)(password|secret|api[_-]?key|token)=([^\\s,]+)")
    def filter(self,record):
        record.msg=self.pat.sub(r"\\1=[REDACTED]",str(record.msg));record.args=();return True
def setup_logging(path="logs/ict_bot.log"):
    os.makedirs(os.path.dirname(path) or ".",exist_ok=True);log=logging.getLogger("ict_bot");log.setLevel(logging.INFO)
    if not log.handlers:
        h=logging.FileHandler(path);h.addFilter(RedactingFilter());h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"));log.addHandler(h)
    return log
