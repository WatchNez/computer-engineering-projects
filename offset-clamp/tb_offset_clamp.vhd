-- Check the bit-level circuit against an independent integer model.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity tb_offset_clamp is
end entity;

architecture bench of tb_offset_clamp is
    signal sample_in, bias_in, corrected : signed(7 downto 0);
    signal clipped : std_logic;
begin
    dut : entity work.offset_clamp(rtl)
        port map (
            sample_in => sample_in,
            bias_in   => bias_in,
            corrected => corrected,
            clipped   => clipped
        );

    stimulus : process
        variable expected : integer;
        variable flag     : std_logic;
        variable count    : natural := 0;
    begin
        for sample in -128 to 127 loop
            for bias in -128 to 127 loop
                sample_in <= to_signed(sample, 8);
                bias_in   <= to_signed(bias, 8);
                wait for 1 ns;

                expected := sample + bias;
                flag := '0';
                if expected < -128 then
                    expected := -128;
                    flag := '1';
                elsif expected > 127 then
                    expected := 127;
                    flag := '1';
                end if;

                assert corrected = to_signed(expected, 8) and clipped = flag
                    report "Mismatch for sample " & integer'image(sample) &
                           " and offset " & integer'image(bias) &
                           ". Expected " & integer'image(expected) &
                           ", clipped=" & std_logic'image(flag) &
                           ". Got " & to_string(corrected) &
                           ", clipped=" & std_logic'image(clipped)
                    severity failure;
                count := count + 1;
            end loop;
        end loop;
        report "PASS " & integer'image(count) & " input pairs" severity note;
        wait;
    end process;
end architecture;
