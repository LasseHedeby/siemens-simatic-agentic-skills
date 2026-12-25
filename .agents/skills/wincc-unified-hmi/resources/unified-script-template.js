//==================================================================================
// (C)Copyright <Company> 2026
//----------------------------------------------------------------------------------
// Title:             HandleMachineStateChange
// Comment/Function:  Event-driven WinCC Unified JavaScript handler template
// Library/Family:    HMI_Templates
// Author:            HMI Engineering
// Target System:     SIMATIC WinCC Unified
// Engineering:       TIA Portal
// Restrictions:      Event-driven ONLY — never bind to a cyclic trigger (HMI-PE018)
// Requirements:      External PLC tags & srv* system-wide HMI tags
//----------------------------------------------------------------------------------
// Change log table:
// Version     | Date       | Expert in charge | Changes applied
//-------------|------------|------------------|------------------------------------
// 001.000.000 | 2026-12-24 | HMI Eng.         | Initial WinCC Unified template
//==================================================================================

/**
 * Triggered on tag value change or button press (never cyclic — HMI-PE018).
 * Reads a batch of tags in one call and updates screen elements by HMI-NF007 prefix.
 *
 * @param {object} item - Calling WinCC Unified screen item or faceplate context
 */
export function HandleMachineStateChange(item) {
  try {
    const tagSet = Tags.CreateTagSet([
      'machineStateCode',
      'isSafetyReleased',
      'srvStationName'
    ]);
    tagSet.Read();

    const stateCode = tagSet('machineStateCode').Value;
    const isSafetyReleased = Boolean(tagSet('isSafetyReleased').Value);
    const stationName = String(tagSet('srvStationName').Value ?? '');

    const txtStatus = item.Parent.FindItem('txtMachineStatus');
    const recWarningBanner = item.Parent.FindItem('recSafetyWarningBanner');

    if (txtStatus) {
      txtStatus.Text = `${stationName}: State ${stateCode}`;
    }

    // Dynamized element starts with Visible = false by default (HMI-PE017)
    if (recWarningBanner) {
      recWarningBanner.Visible = !isSafetyReleased;
    }
  } catch (err) {
    HMIRuntime.Trace(
      `[HandleMachineStateChange] Script error: ${err?.message ?? err}`,
      HMIRuntime.Trace.Enums.hmiTraceSeverity.Error
    );
  }
}
