package com.example.inversiontile;

import android.os.Build;
import android.service.quicksettings.Tile;
import android.service.quicksettings.TileService;
import androidx.annotation.RequiresApi;

import java.io.BufferedReader;
import java.io.DataOutputStream;
import java.io.InputStreamReader;

@RequiresApi(api = Build.VERSION_CODES.N)
public class InvertTileService extends TileService {

    @Override
    public void onStartListening() {
        super.onStartListening();
        updateTileState();
    }

    @Override
    public void onClick() {
        super.onClick();

        new Thread(() -> {
            boolean isCurrentlyEnabled = isDisplayInversionEnabled();
            String newValue = isCurrentlyEnabled ? "0" : "1";

            runRootCommand("settings put secure accessibility_display_inversion_enabled " + newValue);

            updateTileState();
        }).start();
    }

    private void updateTileState() {
        Tile tile = getQsTile();
        if (tile != null) {
            boolean isEnabled = isDisplayInversionEnabled();
            tile.setState(isEnabled ? Tile.STATE_ACTIVE : Tile.STATE_INACTIVE);
            tile.updateTile();
        }
    }

    private boolean isDisplayInversionEnabled() {
        String result = runRootCommand("settings get secure accessibility_display_inversion_enabled");
        return result != null && result.trim().equals("1");
    }

    private String runRootCommand(String command) {
        try {
            Process process = Runtime.getRuntime().exec("su");
            DataOutputStream os = new DataOutputStream(process.getOutputStream());
            BufferedReader is = new BufferedReader(new InputStreamReader(process.getInputStream()));

            os.writeBytes(command + "\n");
            os.writeBytes("exit\n");
            os.flush();

            StringBuilder output = new StringBuilder();
            String line;
            while ((line = is.readLine()) != null) {
                output.append(line);
            }

            process.waitFor();
            return output.toString();
        } catch (Exception e) {
            e.printStackTrace();
            return null;
        }
    }
}
