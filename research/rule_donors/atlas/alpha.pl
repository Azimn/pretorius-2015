use strict;
use warnings;
use JSON::PP;
use Chatbot::Alpha;
my ($dir, $probes) = @ARGV;
srand 217;
my $brain = Chatbot::Alpha->new(default => '<NO MATCH>');
for my $f (sort glob("$dir/*.cba")) {
    open my $in, '<', $f or die $!;
    my @lines = <$in>;
    # Disable Alpha's embedded Perl command records. No network/client wrappers.
    my $status = $brain->stream(join('', map { /^\s*#/ ? "\n" : $_ } @lines));
    die "Unable to parse $f: $status" unless $status == 1;
}
for my $topic (values %{$brain->{_replies}}) {
    for my $rule (values %$topic) {
        die "Unexpected executable rule" if exists $rule->{system};
    }
}
$brain->sort_replies;
open my $in, '<', $probes or die $!;
my $tests = decode_json(do {local $/; <$in>});
for my $visit (sort keys %$tests) {
    for my $text (@{$tests->{$visit}}) {
        (my $msg = lc $text) =~ s/[^a-z0-9 ]//g;
        print encode_json({visit=>$visit,input=>$text,reply=>$brain->reply($visit,$msg)}), "\n";
    }
}
